"""Contrasta el informe de repetición y las huellas por perfil con las columnas distribuidas."""

from pathlib import Path
import hashlib
import json
import numpy as np

if not __debug__:
    raise RuntimeError("Ejecutar sin -O")
folder = Path(__file__).resolve().parent
study = folder.parent
large = study / "results/large"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify_profiles():
    results = read(folder / "cotejo.json")
    profiles = read(folder / "perfiles.json")
    summary = read(large / "summary.json")
    assert results["alcance"] == "completo"
    assert results["coincidencias"] == summary["counts"]["included"] == 7224074
    assert results["perfiles"] == len(profiles) == 5489
    assert results["totales"] == summary["counts"]
    assert results["proyectos"] == summary["projects"]
    assert sha(folder / "perfiles.json") == results["sha256_perfiles"]
    assert results["datos_de_entrada"] == read(large / "portable_data.json")["files"]
    for filename, meta in results["datos_de_entrada"].items():
        assert sha(large / filename) == meta["sha256"]
    order = [
        "code",
        "raw",
        "s2",
        "s4",
        "s8",
        "pre_digest",
        "raw_numeric",
        "diagnostics",
    ]
    with np.load(large / "signature_columns.npz", allow_pickle=False) as data:
        assert set(data.files) == set(order) == set(results["columnas"])
        arrays = [data[k] for k in order]
    assert all(len(a) == results["coincidencias"] for a in arrays)
    # Construye los bytes por lotes, sin reutilizar el bucle de SQLite de cotejar.py.
    arrays = [a.view(np.uint8).reshape(len(a), -1) for a in arrays]
    offset = 0
    seen = set()
    for file in sorted((large / "binary_summaries").glob("*.json")):
        item = read(file)
        name = item["identity"]
        assert name not in seen
        seen.add(name)
        start, stop, digest = profiles[name]
        assert start == offset and stop - start == item["counts"].get("included", 0)
        batch = np.concatenate([a[start:stop] for a in arrays], axis=1)
        assert hashlib.sha256(batch.tobytes()).hexdigest() == digest, name
        offset = stop
    assert seen == set(profiles) and offset == results["coincidencias"]
    return offset


def verify_wine():
    report = read(folder / "wine.json")
    assert report["windows_nativo"] is False
    assert report["python_39"] == read(study / "results/interpreter_check.json")
    assert report["con_adaptador"] == read(study / "results/integration/summary.json")
    assert report["verificacion_compilados"] == read(
        study / "results/compiled/verification.json"
    )
    assert report["pares_compilados_sha256"] == sha(
        study / "results/compiled/pairs.csv"
    )
    assert report["inventario_7zr_26_03"] == len(read(large / "archive_inventory.json"))
    assert len(report["sondas"]) == 256
    for i, (name, digest, error1, error2) in enumerate(report["sondas"]):
        assert name == f"constant_{i:03d}"
        assert digest == sha(study / "data/controlled" / (name + ".exe"))
        assert error1 == "Error to get variables" and error2 == "KeyError: 'offset'"
    text = (study.parent / "output/ESTUDIO_CCBHASH.md").read_text(encoding="utf-8")
    for literal in (
        "ocho columnas de los 7.224.074 registros",
        "256 resultados vacíos",
        "256 errores de clave",
        "Wine 11.0",
        "1.024 llamadas con adaptador",
    ):
        assert literal in text, literal


if __name__ == "__main__":
    verify_wine()
    print("Registros cotejados con las huellas por perfil", verify_profiles())
