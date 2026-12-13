"""Verifica si los textos repetidos del dominio sintético de cuatro nodos
corresponden a la misma estructura simple dirigida alcanzable desde la raíz.
Uso: python -B grafos.py /ruta/al/paquete_1.4
"""

from evaluar import *

vertices = range(4)
options = [list(c) for size in range(5) for c in itertools.combinations(vertices, size)]
by_text = defaultdict(set)
by_canonical = defaultdict(set)
by_reachable = Counter()
stored = {line["feature_text"] for line in csvdata(results / "core/callgraph_digests.csv")}
for edges in itertools.product(options, repeat=4):
    # La raíz está fijada en el vértice 0. No se permuta el orden de importaciones.
    text = ref._get_callgraph(
        "0", [{"name": str(i), "imports": list(map(str, dest))} for i, dest in enumerate(edges)]
    )
    nodes = {0}
    for _ in range(3):
        nodes |= {dest for origin in nodes for dest in edges[origin]}
    by_reachable[len(nodes)] += 1

    # El mínimo lexicográfico sobre todas las permutaciones de vértices
    # alcanzables que mantienen la raíz en la primera posición da un
    # representante canónico de la matriz de adyacencia del grafo apuntado.
    def flatten(order):
        return tuple(j in edges[i] for i in order for j in order)

    label = min(flatten((0,) + tail) for tail in itertools.permutations(nodes - {0}))
    by_text[text].add(label)
    by_canonical[label].add(text)
assert set(by_text) == stored
print(
    json.dumps(
        dict(
            graphs=by_reachable.total(),
            graphs_by_reachable_size=by_reachable,
            distinct_texts=len(by_text),
            distinct_reachable_rooted_graphs=len(by_canonical),
            texts_covering_multiple_distinct_reachable_rooted_graphs=sum(
                len(v) > 1 for v in by_text.values()
            ),
            reachable_rooted_graphs_with_multiple_texts=sum(
                len(v) > 1 for v in by_canonical.values()
            ),
            scope="Directed simple graph domain allowing self-loops, fixed root, at most four reachable nodes, ascending outgoing neighbor labels, all four node descriptors provided.",
        ),
        indent=2,
    )
)
