"""Revisión independiente de resultados sintéticos y de cuatro controles.
Uso: python evaluar.py /ruta/al/paquete_1.4
Requiere el entorno indicado por study/requirements-review.txt.
"""

from pathlib import Path
import contextlib, csv, hashlib, io, itertools, json, math, sys
from collections import Counter, defaultdict
from fractions import Fraction

sys.dont_write_bytecode = True
if not __debug__:
    raise RuntimeError("Ejecutar sin -O")
root = Path(sys.argv[1]).resolve()
results = root / "study/results"
figures = root / "output/figures"
source = root / "ccbhash-src/ccbhash.py"


def sha(x):
    return hashlib.sha256(x).hexdigest()


assert (
    sha(source.read_bytes().replace(b"\r\n", b"\n"))
    == "5522164c0b595db171c74b298b79db23c7dff6185d0232c9c449deacf2946193"
)
sys.path.insert(0, str(source.parent))
import ccbhash as ref


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def csvdata(p):
    with p.open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


weights = {k: int(Fraction(str(v)) * 100) for k, v in ref.weights.items()}
assert (
    all(Fraction(str(ref.weights[k])) == Fraction(n, 100) and n > 0 for k, n in weights.items())
    and sum(weights.values()) == 100
)
textfields = "cfg callgraph opcodes args locals name".split()
widths = {2: "signature", 4: "signature_4bytes", 8: "signature_8bytes"}


def signatures(row):
    for w, key in widths.items():
        assert ref._features_to_hashes(row["features"], w) == row[key]


def addr(b):
    return b.get("offset", b.get("addr"))


def recover(d):
    p = results / d
    comp = d == "compiled"
    raw = {}
    stats = Counter()
    for path in sorted(p.glob("*.raw.json" if comp else "raw/*.json")):
        obj = read(path)
        file = obj["file"]
        binary = (
            root
            / (
                "study/data/compiled"
                if comp
                else "references/binrankbench/tests/test_data/binaries"
            )
            / file
        )
        assert obj["file_sha256"] == sha(binary.read_bytes())
        for x in obj["records"]:
            stats["total"] += 1
            r = x.get("raw_info", x.get("info"))
            if r["ninstrs"] < 10 and r["nbbs"] < 2:
                assert x["status"] == "filtered"
                stats["filtered"] += 1
                continue
            assert x["status"] == "ok"
            v = x["raw_variables"]
            h = x["raw_finf"][0]
            if v is None:
                v = {
                    "bp": h["bpvars"],
                    "sp": h["spvars"],
                    "reg": h.get("regpvars", h.get("regvars")),
                }
            lines = ref._get_variables([dict(bpvars=v["bp"], spvars=v["sp"], regpvars=v["reg"])])
            if any(j["kind"] == "reg" for vs in (v["bp"], v["sp"], v["reg"]) for j in vs):
                stats["reg"] += 1
            code = x["raw_code"]
            blocks = code[0]["blocks"]
            offsets = {addr(b) for b in blocks}
            for b in blocks:
                b["offset"] = addr(b)
            external = sum(b[k] not in offsets for b in blocks for k in ("jump", "fail") if k in b)
            stats["external"] += external
            stats["with_external"] += bool(external)
            with contextlib.redirect_stdout(io.StringIO()):
                f = dict(
                    name=r["name"],
                    nvars=r.get("nlocals", 0) + r.get("nargs", 0),
                    args=lines["args"],
                    locals=lines["vars"],
                    opcodes=ref._get_opcodes(code),
                    nblocks=r["nbbs"],
                    cc=r["cc"],
                    indegree=r["indegree"],
                    outdegree=r["outdegree"],
                    ninstrs=r["ninstrs"],
                    cfg=ref._get_cfg(code),
                    callgraph=ref._get_callgraph(r["name"], obj["raw_callgraph"]),
                    stackframe=r["stackframe"],
                )
            assert f == x["features"]
            key = file + "/" + r["name"]
            assert key not in raw
            contents = [
                [addr(b) - min(offsets), [s["bytes"] for s in b["ops"]]]
                for b in sorted(blocks, key=addr)
            ]
            ops = [v for _, vs in contents for v in vs]
            stats["instructions"] += len(ops)
            raw[key] = (
                f,
                sha(
                    bytes.fromhex("".join(ops))
                    if comp
                    else json.dumps(contents, separators=(",", ":")).encode()
                ),
                external,
                ops,
            )
    rows = read(p / "records.json")
    assert set(raw) == {r["id"] for r in rows} and len(rows) == len(raw)
    for r in rows:
        f, h, e, ops = raw[r["id"]]
        assert r["features"] == f and r["code_sha256" if comp else "recovered_code_sha256"] == h
        signatures(r)
        r["ops"] = ops
        r["external"] = e
    return rows, stats


def score(a, b):
    return sum(w for k, w in weights.items() if a[k] == b[k])


def float_score(a, b, order):
    t = 0.0
    for k in order:
        if a[k] == b[k]:
            t += ref.weights[k]
    return t


def compiled():
    rows, stats = recover("compiled")
    p = results / "compiled"
    by = defaultdict(Counter)
    count = defaultdict(Counter)
    names = defaultdict(Counter)
    distances = defaultdict(Counter)
    assert Counter((r["constant"], r["architecture"], r["optimisation"]) for r in rows) == Counter(
        itertools.product(
            range(64), ("x64", "arm32", "arm64", "riscv64"), ("O0", "O1", "O2", "O3", "Os")
        )
    )
    for r in rows:
        assert r["source_symbol"] == "case_%02d" % r["constant"]
    keyorder = "name nvars args locals opcodes nblocks cc indegree outdegree ninstrs cfg callgraph stackframe".split()
    with (p / "pairs.csv").open() as fo:
        reader = csv.reader(fo)
        next(reader)
        for ((i, a), (j, b)), saved in zip(
            itertools.combinations(enumerate(rows), 2), reader, strict=True
        ):
            ha, hb = a["signature"], b["signature"]
            x, y = a["constant"], b["constant"]
            pos = x == y
            same = a["code_sha256"] == b["code_sha256"]
            d = "calibration" if max(x, y) < 32 else "test" if min(x, y) >= 32 else "cross_split"
            s = score(ha, hb)
            assert saved == list(map(str, [i, j, pos, same, s, d]))
            name = ha["name"] == hb["name"]
            raw = a["features"]["name"] == b["features"]["name"]
            cross = a["architecture"] != b["architecture"]
            assert (ha == hb) == (s == 100)
            by[d, pos][s] += 1
            by[d + "-no-name", pos][s - name] += 1
            c = count[d + "_" + ("positive" if pos else "negative")]
            c["pairs"] += 1
            c["same_bytes"] += same
            c["same_name_digest"] += name
            c["same_name_string"] += raw
            if raw and not pos:
                names[d][a["features"]["name"]] += 1
            if s == 100:
                c["full_and_raw_equal"] += a["features"] == b["features"]
                c["full_and_same_bytes"] += same
            if s == 58 and name:
                distances[d][str(a["architecture"]) + " / " + str(b["architecture"])] += 1
            c["full"] += s == 100
            c["all_except_name"] += s - name == 99
            c["accepted"] += s >= 58
            c["accepted_distinct_bytes"] += s >= 58 and not same
            c["accepted_without_name"] += s - name >= 58
            c["name_tipping_raw_equal"] += s == 58 and raw
            c["name_tipping_digest_only"] += s == 58 and name and not raw
            c["cross_arch"] += cross
            c["cross_arch_accepted"] += cross and s >= 58
            c["float_order_live_58"] += float_score(ha, hb, keyorder) >= 0.58
            c["float_order_saved_58"] += float_score(ha, hb, ha) >= 0.58
            c["float_order_live_100"] += float_score(ha, hb, keyorder) >= 1.0
            c["float_order_saved_100"] += float_score(ha, hb, ha) >= 1.0
    chosen = {}
    plotted = list(csvdata(figures / "compiled_roc.csv"))
    for split in ("calibration", "test"):
        chosen[split] = {
            "distinct_codes": len(
                {r["code_sha256"] for r in rows if (r["constant"] < 32) == (split == "calibration")}
            )
        }
        for omit in (False, True):
            d = split + "-no-name" if omit else split
            dist = [by[d, k] for k in (True, False)]
            positive, negative = [sum(t.values()) for t in dist]
            scores = {}
            roc = read(p / "summary.json")["results"][split]["roc"]
            if not omit:
                assert len(roc) == len(plotted) == 101
            for cut in range(101 - omit):
                tp, fp = [sum(v for k, v in t.items() if k >= cut) for t in dist]
                tpr, fpr = Fraction(tp, positive), Fraction(fp, negative)
                ba = (1 + tpr - fpr) / 2
                scores[cut] = ba
                if not omit:
                    for k, v in dict(
                        threshold=cut / 100,
                        tp=tp,
                        fp=fp,
                        fn=positive - tp,
                        tn=negative - fp,
                        tpr=tpr,
                        fpr=fpr,
                        balanced_accuracy=ba,
                    ).items():
                        assert abs(float(v) - roc[cut][k]) < 1e-14
                        if split == "test":
                            assert abs(float(v) - float(plotted[cut][k])) < 1e-14
            best = max(scores.values())
            chosen[split]["maxBA_no_name" if omit else "maxBA"] = [
                str(best),
                [k for k, v in scores.items() if v == best],
            ]
    return dict(
        raw=stats,
        counts=count,
        thresholds=chosen,
        negative_literal_matches=names,
        positive_name_impact_58=distances,
    )


if __name__ == "__main__":
    print(json.dumps(compiled(), indent=2))
