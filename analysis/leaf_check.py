"""Independent small-order check. Pass the compiled leaf_map executable."""

import subprocess
import sys
from collections import Counter

import networkx as nx
import numpy as np
from diameter_counts import count

for n in range(3, 15):
    trees = list(nx.nonisomorphic_trees(n))
    assert count(n) == Counter(nx.diameter(g) for g in trees)
    if n > 10:
        continue
    lines = [f"{n};" + ",".join(f"{u}-{v}" for u, v in g.edges) + "\n" for g in trees]
    blob = subprocess.check_output([sys.argv[1]], input="".join(lines).encode())
    data = np.frombuffer(blob, dtype="<u8").tolist()
    near = {}
    i = 0
    while i < len(data):
        k, d, l, h, arms, size = data[i : i + 6]
        i += 6
        near[k] = set(data[i : i + size])
        i += size
    assert len(near) == len(trees)

    # Use deletion only. Two shapes are adjacent iff they share a leaf-deleted tree.
    def signature(g):
        def visit(v, p):
            return "(" + "".join(sorted(visit(w, v) for w in g[v] if w != p)) + ")"

        return min(visit(v, None) for v in g)

    def cores(g):
        return {signature(g.subgraph(set(g) - {v})) for v in g if g.degree(v) == 1}

    chunks = list(map(cores, trees))
    expected = nx.Graph()
    expected.add_nodes_from(range(len(trees)))
    expected.add_edges_from(
        (u, v) for u, a in enumerate(chunks) for v, b in enumerate(chunks[:u]) if a & b
    )
    assert nx.is_isomorphic(expected, nx.Graph(near))
print("Complete leaf graphs agree through 10, diameter counts through 14.")
