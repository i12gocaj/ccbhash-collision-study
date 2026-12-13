"""Verifica los dominios, los bits, los intervalos, los estratos y el ensayo de la primera repetición.
Uso: python -B dominios.py /ruta/al/paquete_1.4
"""

from evaluar import *
import random, statistics
from scipy.stats import binom
import numpy as np
from bisect import bisect_right

core = results / "core"


def domain():
    yield "name", {"function_%05d" % i for i in range(65536)}
    for k, tokens in [
        ("opcodes", "add and call cmp div jmp lea load mov mul or pop push ret sub xor".split()),
        (
            "args",
            "int8_t,int16_t,int32_t,int64_t,uint8_t,uint16_t,uint32_t,uint64_t,char,short,int,long,float,double,void *,char *".split(
                ","
            ),
        ),
    ]:
        family = {""}
        for token in sorted(tokens):
            family |= {s + token + ";" for s in family}
        yield k, family
    choices = ["", "0", "1", "2", "3", "0,1", "0,2", "0,3", "1,2", "1,3", "2,3"]
    yield (
        "cfg",
        {
            "".join(f"{i}:{s};" for i, s in enumerate(row))
            for row in itertools.product(choices, repeat=4)
        },
    )
    # Dominio de 4 vértices etiquetados con lazos e importaciones ordenadas.
    options = [list(c) for size in range(5) for c in itertools.combinations("0123", size)]
    yield (
        "callgraph",
        {
            ref._get_callgraph(
                "0", [{"name": str(i), "imports": dest} for i, dest in enumerate(edges)]
            )
            for edges in itertools.product(options, repeat=4)
        },
    )


def counts(h):
    c = Counter(h)
    return dict(
        n=c.total(),
        unique=len(c),
        excess=c.total() - len(c),
        collision_groups=sum(v > 1 for v in c.values()),
        collision_pairs=sum(math.comb(v, 2) for v in c.values()),
        max_group=max(c.values()),
    )


def digest(x, w=2):
    return hashlib.blake2b(x.encode(), digest_size=w).hexdigest()


def text():
    out = {}
    base = read(core / "summary.json")
    plotted = {r["field"]: r for r in csvdata(figures / "partial_collisions.csv")}
    bits = {}
    witnesses = 0
    families = {}
    for field, v in domain():
        n = len(v)
        families[field] = v
        rows = list(csvdata(core / (field + "_digests.csv")))
        assert len(rows) == len(v) and {r["feature_text"] for r in rows} == v
        for i, r in enumerate(rows):
            assert int(r["input_index"]) == i and r["digest_2bytes"] == digest(r["feature_text"])
        out[field] = {"N": n}
        for w in widths:
            h = [digest(r["feature_text"], w) for r in rows]
            stats = counts(h)
            orig = base["text"][field][str(w)]
            assert all(orig[k] == x for k, x in stats.items())
            exp = math.comb(n, 2) / 2 ** (8 * w)
            assert exp == orig["uniform_expected_pairs"]
            out[field]["pairs_" + str(w)] = stats["collision_pairs"]
            if w == 2:
                assert (
                    float(plotted[field]["uniform_expected_pairs"]) == exp
                    and int(plotted[field]["observed_pairs"]) == stats["collision_pairs"]
                )
                a = np.array([int(t, 16) for t in h], dtype="uint16")
                for i in range(16):
                    ones = int(np.count_nonzero(a & (1 << i)))
                    p = min(1.0, 2 * binom.cdf(min(ones, n - ones), n, 0.5))
                    bits[field, i] = [ones, float(p)]
            if w == 4 and field == "name":
                pairs = Counter(h)
                idx = [r["input_index"] for r, hh in zip(rows, h) if pairs[hh] > 1]
                assert len(idx) == 2 and len({rows[int(i)]["digest_2bytes"] for i in idx}) == 2
                out[field]["new_pairs_at_four"] = 1
    assert len(bits) == len(base["uniformity_tests"]) == 80
    adjusted = 0.0
    for rank, k in enumerate(sorted(bits, key=lambda k: bits[k][1])):
        adjusted = max(adjusted, min(1.0, bits[k][1] * (80 - rank)))
        bits[k].append(adjusted)
    for row in base["uniformity_tests"]:
        ones, p, a = bits[row["field"], row["bit"]]
        assert ones == row["ones"] and abs(p - row["p"]) < 1e-10 and abs(a - row["holm_p"]) < 1e-10
    for field in textfields:
        for record in read(core / (field + "_witnesses.json")):
            f, g = record["input_a"], record["input_b"]
            assert {k for k in f if f[k] != g[k]} == {field}
            assert ref._features_to_hashes(f) == ref._features_to_hashes(g) == record["signature"]
            witnesses += 1
    overlap = {
        left + " / " + right: len(families[left] & families[right])
        for left, right in itertools.combinations(families, 2)
        if families[left] & families[right]
    }
    return dict(
        domains=out,
        union_texts=len(set.union(*families.values())),
        overlap=overlap,
        min_holm=min(v[-1] for v in bits.values()),
        bit_tests=len(bits),
        witnesses=witnesses,
    )


def quantitative():
    out = {}
    nums = defaultdict(list)
    for r in csvdata(core / "numeric_intervals.csv"):
        k = r["field"]
        code = int(r["code"])
        low = int(r["low"])
        high = int(r["high"])
        assert low == len(nums[k]) and code == len(set(nums[k]))
        assert high - low + 1 == int(r["count"]) and math.comb(high - low + 1, 2) == int(r["pairs"])
        nums[k].extend([code] * (high - low + 1))
    assert set(nums) == set(weights) - set(textfields)
    for field, listing in nums.items():
        assert len(listing) == 10001
        for x, code in enumerate(listing):
            assert ref._features_to_hashes({field: x})[field] == code
        top = listing[-1]
        assert ref._features_to_hashes({field: 10**100})[field] == top
        out[field] = dict(levels=top + 1, saturation_at=listing.index(top))
    w = read(results / "audit/numeric_witnesses.json")
    covered = set()
    for item in w:
        a, b = item["a"], item["b"]
        assert {k for k in a if a[k] != b[k]} == {item["field"]} and ref._features_to_hashes(
            a
        ) == ref._features_to_hashes(b) == item["signature"]
        covered.add((item["field"], item["signature"][item["field"]]))
    required = {
        (field, code)
        for field, listing in nums.items()
        for code, n in Counter(listing).items()
        if n >= 2
    }
    assert covered == required and len(covered) == len(w)
    return dict(
        levels=out,
        multivalue_codes=len(covered),
        witnesses=len(w),
        unique_pairs=len({json.dumps([r["a"], r["b"]], sort_keys=True) for r in w}),
    )


def strata():
    out = {}
    s = read(core / "synthetic_features.json")
    assert len(s) == len(set(tuple(sorted(r.items())) for r in s)) == 20000
    out["synthetic"] = counts(tuple(sorted(ref._features_to_hashes(r).items())) for r in s)
    assert out["synthetic"] == read(core / "summary.json")["synthetic"]["signatures"]
    seen = set()
    for i in range(6):
        group = read(results / "strata/summary.json")["strata"][i]
        hashsets = {w: [] for w in widths}
        col = defaultdict(set)
        for index, row in enumerate(csvdata(results / "strata" / ("shared_%s.csv" % i))):
            assert index == int(row["index"])
            f = json.loads(row["features"])
            token = tuple(sorted(f.items()))
            assert token not in seen
            seen.add(token)
            for k, v in f.items():
                col[k].add(v)
            for width in widths:
                h = ref._features_to_hashes(f, width)
                assert h == json.loads(row["signature_" + str(width)])
                hashsets[width].append(tuple(sorted(h.items())))
        variable = {k for k in col if len(col[k]) > 1}
        assert (
            variable == set(group["varying_text_fields"])
            and len(variable) == 6 - i
            and "name" in variable
        )
        out[str(i)] = {str(w): counts(x) for w, x in hashsets.items()}
        assert out[str(i)] == group["signatures"]
    assert len(seen) == 120000
    return out


def birthday():
    trials = read(core / "birthday_trials.json")
    values = []
    rng = random.Random(20261006)
    for i, row in enumerate(trials):
        prefix = "birthday/%d/%032x/" % (i, rng.getrandbits(128))
        seen = {}
        for j in range(10000):
            name = prefix + str(j)
            h = digest(name)
            if h in seen:
                assert row == dict(
                    trial=i, evaluated=j + 1, censored=False, a=seen[h], b=name, digest=h
                )
                values.append(j + 1)
                break
            seen[h] = name
    n = len(values)
    assert n == 200
    # Supervivencia por producto directo racional. Para n>1000 la EDF observada ya vale uno.
    exact = [Fraction(0), Fraction(0)]
    for j in range(1, 1000):
        exact.append(1 - (1 - exact[-1]) * Fraction(65536 - j, 65536))
    j0 = next(j for j, v in enumerate(exact) if v >= Fraction(1, 2))
    arr = sorted(values)
    diffs = [abs(Fraction(bisect_right(arr, j), n) - v) for j, v in enumerate(exact)]
    D = max(diffs)
    plotted = list(csvdata(figures / "birthday_cdf.csv"))
    assert len(plotted) == len(exact) == 1001
    for j, r in enumerate(plotted):
        assert (
            int(r["n"]) == j
            and abs(float(exact[j]) - float(r["uniform_cdf"])) < 1e-13
            and bisect_right(arr, j) / n == float(r["empirical_cdf"])
        )
    # Distribución nula discreta por recurrencia, sin logaritmos. Comparamos ambos saltos en todos los puntos enteros.
    cdf = np.zeros(65538, dtype=np.longdouble)
    cdf[2:] = 1 - np.cumprod(1 - np.arange(1, 65537, dtype=np.longdouble) / 65536)
    draws = np.searchsorted(cdf, np.random.default_rng(610062026).random((2000, n)))
    end = max(int(draws.max()), max(values))

    def dist(v):
        return np.max(
            np.abs(
                np.cumsum(np.bincount(v, minlength=end + 1), dtype=np.longdouble) / n
                - cdf[: end + 1]
            )
        )

    d = dist(values)
    assert abs(float(d) - float(D)) < 1e-14
    others = np.array([dist(v) for v in draws])
    k = int((others >= d).sum())
    p = (k + 1) / (len(others) + 1)
    original = read(core / "summary.json")["birthday"]
    assert p == original["monte_carlo_p"] and abs(original["d"] - float(D)) < 1e-14
    return dict(
        n=n,
        median=statistics.median(arr),
        min=min(values),
        max=max(values),
        mean=statistics.mean(values),
        median_model=j0,
        D=float(D),
        D_at=diffs.index(D),
        replicas=int(len(others)),
        extreme=k,
        exact_ties_simulations=int((others == d).sum()),
        p=p,
        se_approx=math.sqrt(p * (1 - p) / len(others)),
    )


if __name__ == "__main__":
    print(
        json.dumps(
            dict(birthday=birthday(), domains=text(), numeric=quantitative(), strata=strata()),
            indent=2,
        )
    )
