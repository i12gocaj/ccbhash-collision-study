"""Evalúa los umbrales de enteros y el efecto de comparar float sin tolerancia.
Uso: python -B redondeo.py /ruta/al/paquete_1.4
"""

from evaluar import *
import ast


def extraction_order():
    tree = ast.parse(source.read_bytes())
    orders = []
    for func in tree.body:
        if isinstance(func, ast.FunctionDef) and func.name in (
            "calculate_ccbhash",
            "calculate_ccbhash_and_graphs",
        ):
            for t in ast.walk(func):
                if (
                    isinstance(t, ast.Assign)
                    and isinstance(t.targets[0], ast.Name)
                    and t.targets[0].id == "f_attr"
                ):
                    orders.append(tuple(ast.literal_eval(k) for k in t.value.keys))
    assert len(orders) == 2 and orders[0] == orders[1] and set(orders[0]) == set(weights)
    return orders[0]


order = extraction_order()


def run(d):
    rows = read(results / d / "records.json")
    cuts = [50, 75, 90, 100]
    out = {}
    for mode in ("extraction", "saved_sorted"):
        totals = {p: Counter() for p in cuts}
        n = 0
        for a, b in itertools.combinations(rows, 2):
            if a["recovered_code_sha256"] == b["recovered_code_sha256"]:
                continue
            n += 1
            ah, bh = a["signature"], b["signature"]
            if mode == "extraction":
                ah, bh = ({k: t[k] for k in order} for t in (ah, bh))
            else:
                assert list(ah) == sorted(ah) and list(bh) == sorted(bh)
            exact = score(ah, bh)
            direct = ref.compare_function(ah, {"f": {"g": {"b": bh}}})["f/g/b"]
            reverse = ref.compare_function(bh, {"f": {"g": {"a": ah}}})["f/g/a"]
            assert reverse == direct and abs(direct - exact / 100) < 1e-12
            for cut in cuts:
                exact_gate = exact >= cut
                floating_gate = direct >= cut / 100
                tolerance_gate = direct >= cut / 100 - 1e-12
                assert tolerance_gate == exact_gate
                t = totals[cut]
                t["integer"] += int(exact_gate)
                t["float_no_tolerance"] += int(floating_gate)
                t["with_tolerance"] += int(tolerance_gate)
                if exact_gate != floating_gate:
                    t["mismatches"] += 1
        out[mode] = dict(N=n, thresholds=totals)
    return out


print(
    json.dumps(
        dict(
            extraction_order=order,
            controls={k: run(k) for k in ("fresh_corpus", "fresh_corpus_6.0.4-wasi")},
        ),
        indent=2,
    )
)
