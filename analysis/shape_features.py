"""Recover structural predictors from unlabeled input, then attach archived odd costs.
Run in routing/ next to train.trees and test.trees, with ../matched.bin.
"""

import math
from collections import Counter
from itertools import chain
from multiprocessing import Pool

import numpy as np


def features(line):
    graph = [[] for _ in range(25)]
    for e in line.strip().split(";")[1].split(","):
        a, b = map(int, e.split("-"))
        graph[a].append(b)
        graph[b].append(a)

    def bfs(x):
        seq = [x]
        parent = {x: None}
        for v in seq:
            for u in graph[v]:
                if u not in parent:
                    parent[u] = v
                    seq.append(u)
        path = []
        v = seq[-1]
        while v is not None:
            path.append(v)
            v = parent[v]
        return path

    path = bfs(bfs(0)[0])

    # Return the same canonical code as tree_cert, and count all equal child groups.
    def enc(v, p):
        children = [enc(u, v) for u in graph[v] if u != p]
        codes = sorted(c[0] for c in children)
        mult = Counter(codes)
        aut = math.prod(c[1] for c in children) * math.prod(
            math.factorial(m) for m in mult.values()
        )
        repeats = sum(c[2] for c in children) + sum(
            m - 1 for k, m in mult.items() if k != 2
        )
        key = 1
        for code in codes:
            key = (key << code.bit_length()) | code
        return key << 1, aut, repeats

    roots = {path[len(path) // 2], path[(len(path) - 1) // 2]}
    vals = [enc(v, -1) for v in roots]
    if len({v[1:] for v in vals}) != 1:
        raise ValueError("centre disagreement")
    key, aut, rep = min(vals)
    d = list(map(len, graph))
    fans = Counter(adj[0] for adj in graph if len(adj) == 1)
    leaf_aut = math.prod(math.factorial(x) for x in fans.values())
    return (
        key,
        d.count(1),
        len(path) - 1,
        max(d),
        sum(x * x for x in d),
        len(fans),
        max(fans.values()),
        math.log2(leaf_aut),
        math.log2(aut // leaf_aut),
        rep,
    )


if __name__ == "__main__":
    with Pool(16) as pool, open("train.trees") as a, open("test.trees") as b:
        data = np.array(pool.map(features, chain(a, b), chunksize=1000))
    # All keys fit exactly in 50 bits.
    keys = data[:, 0].astype("uint64")
    if len(np.unique(keys)) != 200000:
        raise ValueError("duplicate or missing shapes")
    full = np.memmap("../matched.bin", mode="r", dtype="uint64").reshape(-1, 3)
    at = np.searchsorted(full[:, 0], keys)
    if not np.array_equal(full[at, 0], keys):
        raise ValueError("unmatched")
    np.save("shapes/features.npy", np.column_stack((data, full[at, 1])))
    print("matched", len(keys), "odd at least 100k", sum(full[at, 1] >= 100000))
