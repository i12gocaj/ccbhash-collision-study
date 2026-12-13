"""Análisis descriptivos posteriores al protocolo 1.3. Usar Python 3.12.
python study/reanalysis.py --deposito --guardar
Sin --deposito basta el repositorio. Con --guardar se requieren ambas columnas.
"""
from common import ROOT, dump, ccb
if not __debug__:
    raise RuntimeError("Verificación incompatible con -O")
import argparse
import csv
import gzip
import hashlib
import itertools
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

PESOS = dict(opcodes=25, cfg=16, cc=15, outdegree=9, ninstrs=7, callgraph=6,
             args=4, locals=4, nvars=4, nblocks=4, indegree=3, stackframe=2, name=1)


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def medir(hist, umbral):
    vp, fn, fp, vn = [sum(n for (igual, valor), n in hist.items()
                          if igual == etiqueta and (valor >= umbral) == aceptado)
                      for etiqueta in (True, False) for aceptado in (True, False)]
    exactitud = (Fraction(vp, vp + fn) + Fraction(vn, fp + vn)) / 2
    return dict(vp=vp, fn=fn, fp=fp, vn=vn, sensibilidad=vp/(vp+fn),
                aceptacion_distintas=fp/(fp+vn), exactitud_equilibrada=float(exactitud))


def compilacion(base):
    registros = leer(base / "compiled/records.json")
    assert len(registros) == 1280 and sum(PESOS.values()) == 100
    salida = {}
    for grupo in ("calibracion", "evaluacion", "total"):
        filas = [r for r in registros if grupo == "total" or
                 (r["constant"] < 32) == (grupo == "calibracion")]
        h = {k: Counter() for k in ("firma", "sin_nombre", "solo_nombre",
                                    "misma_arquitectura", "otra_arquitectura", "codigo_distinto")}
        nombres_negativos_literales = 0
        for a, b in itertools.combinations(filas, 2):
            x, y = a["signature"], b["signature"]
            coincide = a["constant"] == b["constant"]
            nombre = int(x["name"] == y["name"])
            if not coincide and nombre and a["features"]["name"] == b["features"]["name"]:
                nombres_negativos_literales += 1
            puntos = sum(p for k, p in PESOS.items() if x[k] == y[k])
            h["firma"][coincide, puntos] += 1
            h["sin_nombre"][coincide, puntos - nombre] += 1
            h["solo_nombre"][coincide, nombre] += 1
            misma = a["architecture"] == b["architecture"]
            h["misma_arquitectura" if misma else "otra_arquitectura"][coincide, puntos] += 1
            if a["code_sha256"] != b["code_sha256"]:
                h["codigo_distinto"][coincide, puntos] += 1
        # Sobre 99 puntos, 0,58 exige al menos 58 (0,58 x 99 = 57,42).
        res = {k: medir(hist, 1 if k == "solo_nombre" else 58) for k, hist in h.items()}
        res["iguales_13"] = medir(h["firma"], 100)
        res["iguales_12_sin_nombre"] = medir(h["sin_nombre"], 99)
        res["codigo_distinto_iguales_13"] = medir(h["codigo_distinto"], 100)
        res["solo_58_puntos"] = dict(positivos=h["firma"][True, 58],
                                      negativos=h["firma"][False, 58])
        res["maxima_exactitud_sin_nombre"] = max(
            medir(h["sin_nombre"], t)["exactitud_equilibrada"] for t in range(100))
        res["codigos_unicos"] = len({r["code_sha256"] for r in filas})
        res["negativos_mismo_nombre_literal"] = nombres_negativos_literales
        salida[grupo] = res
    return salida


def nombres(base):
    grupos = {}
    pares = nuevos = 0
    with (base / "core/name_digests.csv").open(encoding="utf-8", newline="") as src:
        for fila in csv.DictReader(src):
            texto = fila["feature_text"].encode()
            corto = hashlib.blake2b(texto, digest_size=2).hexdigest()
            assert corto == fila["digest_2bytes"]
            largo = hashlib.blake2b(texto, digest_size=4).digest()
            anteriores = grupos.setdefault(largo, [])
            pares += len(anteriores)
            nuevos += sum(a != corto for a in anteriores)
            anteriores.append(corto)
    return dict(pares_4_bytes=pares, antes_distintos_a_2_bytes=nuevos)


def deposito(base):
    import numpy as np
    ruta = base / "large"
    meta = leer(ruta / "portable_data.json")
    resumen = leer(ruta / "summary.json")
    for nombre in ("record_ids.csv.gz", "signature_columns.npz"):
        with (ruta / nombre).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == meta["files"][nombre]["sha256"]
    n = meta["records"]
    proyecto, arquitectura, perfil, nombre = np.empty((4, n), dtype=np.int32)
    perfiles, nombres_id, proyectos, arquitecturas = {}, {}, {}, {}
    ultimo = None
    repetidos = 0
    with gzip.open(ruta / "record_ids.csv.gz", "rt", encoding="utf-8", newline="") as f:
        lector = csv.reader(f)
        assert next(lector) == ["record_index", "binary", "name", "address"]
        for i, (indice, b, nom, direccion) in enumerate(lector):
            assert int(indice) == i
            if b != ultimo:
                assert b not in perfiles
                pr, info = b.split("/", 1)
                ar = info.split("-")[0]
                p = proyectos.setdefault(pr, len(proyectos))
                a = arquitecturas.setdefault(ar, len(arquitecturas))
                k = perfiles.setdefault(b, len(perfiles))
                vistos, direcciones = set(), set()
                ultimo = b
            m = nombres_id.setdefault(nom, len(nombres_id))
            proyecto[i], arquitectura[i], perfil[i], nombre[i] = p, a, k, m
            assert direccion not in direcciones
            direcciones.add(direccion)
            repetidos += int(m in vistos)
            vistos.add(m)
    assert i + 1 == n
    with np.load(ruta / "signature_columns.npz", allow_pickle=False) as datos:
        firma, codigo, bruto, previo, avisos = (datos[k] for k in
            ("s2", "code", "raw", "pre_digest", "diagnostics"))
        cantidades = datos["raw_numeric"]
        assert cantidades.shape == (n, 7)
        assert all(len(x) == n for x in (firma, codigo, bruto, previo, avisos))
    # Segunda vía para los recuentos por procedencia. Una tabla por clase
    # repetida y combinaciones de categorías, con pares calculados por tamaños.
    # No se recorren los pares para esta vía.
    def contraste(ordered, sizes):
        suma = Counter()
        for start, count in zip(comienzos[tamanos>1],sizes[sizes>1]):
            grupo = ordered[start:start+count]
            codigos = Counter()
            proyectos_grupo = Counter()
            conjuntos = Counter()
            for j in grupo:
                cod=bytes(codigo[j])
                codigos[cod]+=1
                proyectos_grupo[proyecto[j]]+=1
                conjuntos[proyecto[j],cod]+=1
            suma["registros"]+=int(count) if len(codigos)>1 else 0
            suma["pares"]+=int(count)*(int(count)-1)//2-sum(m*(m-1)//2 for m in codigos.values())
            for pr,m in proyectos_grupo.items():
                suma[int(pr)]+=m*(m-1)//2
            for (pr,_),m in conjuntos.items():
                suma[int(pr)]-=m*(m-1)//2
        return suma

    # Dentro de cada clase ordenada, emparejar cada fila con todas las
    # posteriores, una distancia cada vez. Sin matriz cuadrada de 7,2 millones.
    orden = np.argsort(firma, kind="stable")
    f = firma[orden]
    comienzos = np.r_[0, np.flatnonzero(f[1:] != f[:-1]) + 1]
    tamanos = np.diff(np.r_[comienzos, n])
    totales, por_proyecto, por_etapa = Counter(), Counter(), Counter()
    con_par, con_par_previo, con_par_nuevo = np.zeros((3, n), dtype=bool)
    activos = np.flatnonzero(f[1:] == f[:-1])
    for distancia in range(1, int(max(tamanos))):
        if distancia > 1:
            activos = activos[activos + distancia < n]
            activos = activos[f[activos] == f[activos + distancia]]
        izq, der = orden[activos], orden[activos + distancia]
        totales["todos"] += len(izq)
        distintos = codigo[izq] != codigo[der]
        u, v = izq[distintos], der[distintos]
        totales["codigo_distinto"] += len(u)
        mismo = proyecto[u] == proyecto[v]
        interno = perfil[u] == perfil[v]
        nom = nombre[u] == nombre[v]
        for etiqueta, mascara in {
                "mismo_proyecto": mismo, "mismo_nombre": nom, "mismo_perfil": interno,
                "mismo_proyecto_y_nombre": mismo & nom,
                "misma_arquitectura": arquitectura[u] == arquitectura[v],
                "con_algun_aviso": (avisos[u] > 0) | (avisos[v] > 0)}.items():
            totales[etiqueta] += int(mascara.sum())
        for pr, cuenta in enumerate(np.bincount(proyecto[u[mismo]])):
            por_proyecto[pr] += int(cuenta)
        representacion = bruto[u] == bruto[v]
        compresion = previo[u] != previo[v]
        iz, de = u[compresion], v[compresion]
        por_etapa["compresion_con_cantidades_distintas"] += int(np.any(cantidades[iz] != cantidades[de], axis=1).sum())
        por_etapa["compresion_con_aviso"] += int(((avisos[iz] > 0) | (avisos[de] > 0)).sum())
        con_par[u] = con_par[v] = True
        con_par_previo[u[~compresion]] = con_par_previo[v[~compresion]] = True
        con_par_nuevo[u[compresion]] = con_par_nuevo[v[compresion]] = True
        assert not (representacion & compresion).any()
        assert not (~compresion & ~nom).any()
        for etapa, mask in (("bruto", representacion), ("cuantizacion", ~representacion & ~compresion),
                            ("compresion", compresion)):
            por_etapa[etapa] += int(mask.sum())
            por_etapa[etapa + "_internos"] += int((mask & interno).sum())
            por_etapa[etapa + "_nombres_distintos"] += int((mask & ~nom).sum())
            por_etapa[etapa + "_proyectos_distintos"] += int((mask & ~mismo).sum())
    assert totales["todos"] == int((tamanos * (tamanos-1) // 2).sum())
    assert totales["todos"] == resumen["collision_counts"]["s2"]["all_equal_pairs"]
    assert totales["codigo_distinto"] == resumen["collision_counts"]["s2"]["distinct_recovered_code_collision_pairs"]
    assert totales["mismo_perfil"] == resumen["collision_pair_partition"]["s2"]["within_binary"]["distinct_recovered_code_collision_pairs"]
    assert por_etapa["compresion"] == resumen["mechanism_pairs"]["added_by_text_digest"]["s2"]
    doble=contraste(orden,tamanos)
    assert doble["registros"]==int(con_par.sum())
    assert doble["pares"]==totales["codigo_distinto"]
    assert all(doble[i]==por_proyecto[i] for i in proyectos.values())
    assert totales['mismo_proyecto']==sum(por_proyecto.values())
    assert por_etapa['bruto']==resumen['mechanism_pairs']['representation']
    assert por_etapa['cuantizacion']==resumen['mechanism_pairs']['added_by_quantisation']
    assert n==resumen["counts"]["included"] and len(comienzos)==resumen["collision_counts"]["s2"]["unique"]
    return dict(registros=n, perfiles_con_datos=len(perfiles), nombres_unicos=len(nombres_id),
                excedentes_nombre_internos=repetidos, firmas_distintas=len(comienzos),
                registros_con_par_distinto=int(con_par.sum()),
                registros_con_par_anadido=int(con_par_nuevo.sum()),
                registros_con_par_solo_por_compresion=int((con_par & ~con_par_previo).sum()),
                pares=totales, etapas_codigo_distinto=por_etapa,
                internos_por_proyecto_codigo_distinto={p:por_proyecto[i] for p,i in proyectos.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resultados", type=Path, default=ROOT / "study/results")
    parser.add_argument("--deposito", action="store_true")
    parser.add_argument("--guardar", action="store_true")
    args = parser.parse_args()
    assert {k:round(v*100) for k,v in ccb.weights.items()}==PESOS
    if args.guardar and not args.deposito:parser.error("--guardar requiere --deposito")
    informe = dict(compilacion=compilacion(args.resultados), nombres=nombres(args.resultados))
    if args.deposito:
        informe["deposito"] = deposito(args.resultados)
    if args.guardar:
        informe["script_sha256"]=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        dump(args.resultados/"reanalysis.json",informe)
    print(json.dumps(informe, ensure_ascii=False, indent=2))
