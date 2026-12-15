"""Find a shortest route out of the negative set or the certified candidate ball."""

import json
import sys
from pathlib import Path

import numpy as np
from leaf_io import key, load


def walk(root, n):
    f = json.loads((root / f"{n}.json").read_text())
    info, A = load(
        n, f.get("candidates", f["negative"]), root / f"{n}.input", root / f"{n}.moves"
    )
    live = np.ones(len(info), dtype=int)
    depth = np.zeros(len(info), dtype=int)
    while live.any():
        depth += live
        live = (A @ live == info[:, 5]).astype(int)
    distance = dict(zip(info[:, 0], depth))
    # Try a hub with as many 2-edge legs as possible, plus one leaf at even orders.
    g = [set() for _ in range(n)]

    def link(a, b):
        g[a].add(b)
        g[b].add(a)

    for v in range(1, n, 2):
        link(0, v)
        if v + 1 < n:
            link(v, v + 1)
    start = key(g)
    D = int(depth.max())
    assert distance.get(start) == D, (n, start, D, distance.get(start))
    if "bounds" in f:
        assert f["witness"]["seed"] == start and f["witness"]["depth"] == D
    moves = []
    for remaining in range(D, 0, -1):
        # Prefer extending a single branch, preserving the first spokes as anchors.
        candidates = []
        for v in range(1, n):
            if len(g[v]) != 1:
                continue
            p = next(iter(g[v]))
            g[p].remove(v)
            for u in range(n):
                if u in (p, v):
                    continue
                g[v] = {u}
                g[u].add(v)
                if distance.get(key(g), 0) == remaining - 1:
                    candidates.append(
                        (
                            int(p != 0 and p in g[0]),
                            int(u != 0 and u not in g[0]),
                            -u,
                            v,
                            p,
                        )
                    )
                g[u].remove(v)
            g[v] = {p}
            g[p].add(v)
        _, _, neg_u, v, p = max(candidates)
        g[p].remove(v)
        g[v].clear()
        link(v, -neg_u)
        moves.append([v, p, -neg_u])
    assert key(g) not in distance
    edges = ",".join(f"{v}-{u}" for v in range(n) for u in sorted(g[v]) if v < u)
    (root / f"{n}.walk").write_text(json.dumps(moves))
    print(f"{n};{edges}", flush=True)


if __name__ == "__main__":
    for k in sys.argv[2:]:
        walk(Path(sys.argv[1]), int(k))
