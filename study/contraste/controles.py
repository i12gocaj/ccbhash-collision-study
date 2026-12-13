"""Uso desde la carpeta de scripts con Python sin optimización: python -B controles.py /ruta/al/paquete_1.4"""

from evaluar import *


def secondary():
    base = root / "references/binrankbench/tests/test_data/bin2ml"
    stat = Counter()
    refs = {r["id"]: r for r in read(results / "corpus/records.json")}
    keep = set()
    for path in sorted(base.glob("*_finfo.json")):
        binary = path.name[: -len("_finfo.json")]
        cfg = read(base / (binary + "_cfg.json"))
        byname = {c[0]["name"]: c for c in cfg if c}
        assert len(byname) == sum(bool(c) for c in cfg)
        varsByName = read(base / (binary + "_fvars.json"))
        graph = read(base / (binary + "_cg.json"))
        for info in read(path):
            stat["total"] += 1
            name = info["name"]
            if info["ninstrs"] < 10 and info["nbbs"] < 2:
                stat["filtered"] += 1
                continue
            if name not in byname:
                stat["missing_cfg"] += 1
                continue
            if name not in varsByName:
                stat["missing_variables"] += 1
                continue
            c = byname[name]
            assert addr(c[0]) == addr(info)
            v = varsByName[name]
            lines = ref._get_variables([dict(bpvars=v["bp"], spvars=v["sp"], regpvars=v["reg"])])
            blocks = c[0]["blocks"]
            for b in blocks:
                b["offset"] = addr(b)
            origin = min(map(addr, blocks))
            contents = [
                [addr(b) - origin, [o["bytes"] for o in b["ops"]]] for b in sorted(blocks, key=addr)
            ]
            with contextlib.redirect_stdout(io.StringIO()):
                f = dict(
                    name=name,
                    nvars=info.get("nlocals", 0) + info.get("nargs", 0),
                    args=lines["args"],
                    locals=lines["vars"],
                    opcodes=ref._get_opcodes(c),
                    nblocks=info["nbbs"],
                    cc=info["cc"],
                    indegree=info["indegree"],
                    outdegree=info["outdegree"],
                    ninstrs=info["ninstrs"],
                    cfg=ref._get_cfg(c),
                    callgraph=ref._get_callgraph(name, graph),
                    stackframe=info["stackframe"],
                )
            key = binary + "/" + name
            assert key not in keep
            keep.add(key)
            r = refs[key]
            assert r["features"] == f
            assert r["recovered_code_sha256"] == sha(
                json.dumps(contents, separators=(",", ":")).encode()
            )
            signatures(r)
            r["ops"] = [v for _, vs in contents for v in vs]
            r["external"] = None
            stat["retained"] += 1
    assert keep == refs.keys()
    return list(refs.values()), stat


def controls(d):
    rows, stat = secondary() if d == "corpus" else recover(d)
    detail = {}
    for drop in [False] if d == "corpus" else [False, True]:
        keep = [x for x in rows if not drop or not x["external"]]
        groups = Counter(r["binary"] for r in keep)
        totals = defaultdict(Counter)
        differences = []
        inflated = []
        excluded = []
        hist = defaultdict(Counter)
        components = Counter()
        if not drop:
            path = results / d
        else:
            path = results / (
                "closed_cfg_corpus_" + ("5.8.8" if d == "fresh_corpus" else "6.0.4-wasi")
            )
        logged = csvdata(path / "pairs.csv")
        for a, b in itertools.combinations(keep, 2):
            h = a["signature"]
            j = b["signature"]
            f = a["features"]
            g = b["features"]
            same = a["binary"] == b["binary"]
            if a["recovered_code_sha256"] == b["recovered_code_sha256"]:
                excluded.append([a["id"], b["id"]])
                continue
            s = score(h, j)
            u = score(f, g)
            delta = [k for k in h if h[k] == j[k] and f[k] != g[k]]
            components.update(delta)
            extra = sum(weights[k] for k in delta if k in textfields)
            assert s - u == sum(weights[k] for k in delta)
            if extra:
                inflated.append([a["id"], b["id"], s, s - extra])
            if s == 100:
                ops1 = a["ops"]
                ops2 = b["ops"]
                differences.append(
                    [
                        a["id"],
                        b["id"],
                        len(ops1),
                        sum(x != y for x, y in zip(ops1, ops2, strict=True)),
                        f == g,
                        f["cfg"],
                        h["cfg"],
                    ]
                )
            for group in ("all", "same" if same else "cross"):
                t = totals[group]
                t["pairs"] += 1
                hist[group][s] += 1
                for cut in [50, 75, 90, 100]:
                    t["at_least_" + str(cut)] += s >= cut
                    t["elevated_through_" + str(cut)] += s - extra < cut <= s
                for w, k in widths.items():
                    t["full_" + str(w)] += a[k] == b[k]
            saved = next(logged)
            expect = dict(
                id_a=a["id"],
                id_b=b["id"],
                same_binary=str(same),
                same_recovered_code="False",
                score=s / 100,
                score_without_text_compression=(s - extra) / 100,
                score_exact_features=u / 100,
                added_compression_weight=extra / 100,
                full_signature_equal=str(h == j),
            )
            for k, v in expect.items():
                assert (saved[k] if isinstance(v, str) else float(saved[k])) == v, (
                    k,
                    saved[k],
                    v,
                    d,
                )
        assert next(logged, None) is None
        if d == "fresh_corpus" and not drop:
            plotted = list(csvdata(figures / "corpus_score_tail.csv"))
            assert len(plotted) == 202
            for index, r in enumerate(plotted):
                group = "same" if index < 101 else "cross"
                n = sum(hist[group].values())
                count = sum(hh for k, hh in hist[group].items() if k >= index % 101)
                assert [
                    r["same_binary"],
                    float(r["threshold"]),
                    int(r["pairs"]),
                    int(r["pairs_ge_threshold"]),
                    float(r["fraction"]),
                ] == [str(group == "same"), index % 101 / 100, n, count, count / n]
        detail["closed" if drop else "all"] = dict(
            by_binary=groups,
            n=len(keep),
            pairs=totals,
            added_by_component=components,
            full=differences,
            inflated=inflated,
            excluded=excluded,
        )
    return dict(records=stat, comparison=detail)


if __name__ == "__main__":
    print(
        json.dumps(
            {d: controls(d) for d in ["fresh_corpus", "fresh_corpus_6.0.4-wasi", "corpus"]},
            indent=2,
        )
    )
