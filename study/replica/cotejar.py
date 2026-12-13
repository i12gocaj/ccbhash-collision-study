"""Revisa las filas de cada base regenerada, en el orden de exportación, con las columnas de la distribución."""

import sys
import sqlite3
import csv
import gzip
import json
import hashlib
import time
import collections
import numpy as np
from pathlib import Path

if not __debug__:
    raise RuntimeError("Ejecutar sin -O")


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load(p):
    return json.loads(p.read_bytes())


def main():
    if len(sys.argv) != 4:
        raise SystemExit(
            "Uso: python cotejar.py carpeta_regenerada bruto.7z directorio_nuevo"
        )
    origen = Path(__file__).resolve().parents[1] / "results/large"
    nueva = Path(sys.argv[1]).resolve()
    bruto = Path(sys.argv[2]).resolve()
    salida = Path(sys.argv[3]).resolve()
    if salida.exists():
        raise FileExistsError(salida)
    base = nueva / "study/results/large"
    assert not base.samefile(origen)
    directorio = nueva / ".tools/datasets/work/databases"
    expected = load(origen / "summary.json")
    perfiles = sorted((origen / "binary_summaries").glob("*.json"))
    assert (
        len(perfiles)
        == len(list(directorio.glob("*.sqlite")))
        == len(list((base / "binary_summaries").glob("*.json")))
        == 5489
    )
    deposit = load(origen.parent / "large_deposit.json")
    assert bruto.stat().st_size == deposit["bytes"] and sha(bruto) == deposit["sha256"]
    assert load(base / "summary.json") == expected
    assert load(base / "collision_witnesses.json") == load(
        origen / "collision_witnesses.json"
    )
    for a, b in zip(
        load(origen / "archive_inventory.json"),
        load(base / "archive_inventory.json"),
        strict=True,
    ):
        assert a["Path"].replace(chr(92), "/") == b["Path"].replace(chr(92), "/")
        for k in ("Size", "CRC", "Block", "Packed Size", "Method"):
            assert a[k] == b[k]
    checks = load(origen / "portable_data.json")
    for f, m in checks["files"].items():
        assert sha(origen / f) == m["sha256"]
    with np.load(origen / "signature_columns.npz", allow_pickle=False) as data:
        d = {k: data[k] for k in data.files}
    assert set(d) == set("code raw s2 s4 s8 raw_numeric diagnostics pre_digest".split())
    assert all(len(v) == checks["records"] for v in d.values())
    n = 0
    checked = 0
    counts = collections.Counter()
    projects = collections.Counter()
    affected = warnings = 0
    report = {}
    with gzip.open(
        origen / "record_ids.csv.gz", "rt", encoding="utf-8", newline=""
    ) as f:
        reader = csv.reader(f)
        assert next(reader) == ["record_index", "binary", "name", "address"]
        for j, s in enumerate(perfiles):
            a = load(s)
            id = a["identity"]
            count = a["counts"].get("included", 0)
            assert load(base / "validation_samples" / s.name) == load(
                origen / "validation_samples" / s.name
            )
            b = load(base / "binary_summaries" / s.name)
            for k in ("identity", "counts", "input_crc32", "status", "database"):
                assert a[k] == b[k], (s, k)
            counts.update(b["counts"])
            projects[id.split("/")[0]] += count
            db = sqlite3.connect(
                (directorio / b["database"]).resolve().as_uri() + "?mode=ro", uri=True
            )
            assert db.execute("pragma quick_check").fetchall() == [("ok",)]
            lo = n
            agg = hashlib.sha256()
            for name, addr, code, raw, s2, s4, s8, num, txt, warn in db.execute(
                "select * from records order by rowid"
            ):
                assert next(reader) == [str(n), id, name, str(addr)], (
                    n,
                    id,
                    name,
                    addr,
                )
                assert len(txt) == 192 and s2[-7:] == s4[-7:] == s8[-7:]
                pre = hashlib.sha256(txt + s2[-7:]).digest()
                for k, v in zip(
                    ("code", "raw", "s2", "s4", "s8", "pre_digest"),
                    (code, raw, s2, s4, s8, pre),
                    strict=True,
                ):
                    assert d[k][n].tobytes() == v, (id, n, k)
                    agg.update(v)
                assert d["raw_numeric"][n].tolist() == json.loads(num), (
                    id,
                    n,
                    "raw_numeric",
                )
                assert int(d["diagnostics"][n]) == warn, (id, n, "diagnostics")
                agg.update(d["raw_numeric"][n].tobytes())
                agg.update(d["diagnostics"][n].tobytes())
                affected += int(warn > 0)
                warnings += warn
                n += 1
                checked += 1
            db.close()
            assert n - lo == count
            report[id] = [lo, n, agg.hexdigest()]
            if len(report) % 500 == 0:
                print(time.strftime("%T"), len(report), checked, flush=True)
        assert next(reader, None) is None and n == 7224074
    assert (
        checked == counts["included"]
        and warnings == counts["serialization_diagnostics"]
        and affected == counts["functions_with_diagnostics"]
    )
    assert (
        counts == expected["counts"]
        and projects == expected["projects"]
        and len(report) == 5489
        and checked == n
    )
    salida.mkdir(parents=True)
    per = salida / "perfiles.json"
    per.write_text(
        json.dumps(report, sort_keys=True, indent=1) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    result = {
        "alcance": "completo",
        "coincidencias": checked,
        "perfiles": len(report),
        "totales": dict(counts),
        "proyectos": dict(projects),
        "sha256_perfiles": sha(per),
        "columnas": list(d),
        "identificadores": ["record_index", "binary", "name", "address"],
        "datos_de_entrada": checks["files"],
    }
    ref = Path(__file__).resolve().parent
    assert report == load(ref / "perfiles.json")
    assert result == load(ref / "cotejo.json")
    print(json.dumps(result), flush=True)
    (salida / "cotejo.json").write_text(
        json.dumps(result, sort_keys=True, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
