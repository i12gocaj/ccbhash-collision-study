"""Vuelve a generar los resultados en memoria y los contrasta con los entregados."""

from pathlib import Path
import math, json, subprocess, sys

if not __debug__:
    raise RuntimeError("Ejecutar sin -O")
if len(sys.argv) != 2:
    raise SystemExit("Uso: python -B comprobar.py /ruta/al/paquete_1.4.1")
folder = Path(__file__).resolve().parent
repo = Path(sys.argv[1]).resolve()


def verify(x, y):
    assert type(x) == type(y), (type(x), type(y))
    if type(x) == dict:
        assert x.keys() == y.keys()
        for k in x:
            verify(x[k], y[k])
    elif type(x) == list:
        for i, j in zip(x, y, strict=True):
            verify(i, j)
    elif type(x) == float:
        assert math.isclose(x, y, rel_tol=0, abs_tol=1e-12), (x, y)
    else:
        assert x == y, (x, y)


# setup.ps1 installs the pinned libraries in the working copy.
import os
environment = os.environ.copy()
libraries = repo / ".tools" / "python"
if os.name == "nt" and libraries.is_dir():
    environment["PYTHONPATH"] = os.pathsep.join(
        filter(None, [str(libraries), environment.get("PYTHONPATH")])
    )

for script in (
    "evaluar",
    "controles",
    "ocurrencias",
    "redondeo",
    "dominios",
    "contraste_discreto",
    "grafos",
):
    name = "compiled" if script == "evaluar" else script
    saved = json.loads((folder / (name + ".json")).read_text(encoding="utf-8"))
    rerun = json.loads(
        subprocess.check_output([sys.executable, "-B", str(folder / (script + ".py")), str(repo)], env=environment)
    )
    verify(rerun, saved)
    print(script, "OK", flush=True)
