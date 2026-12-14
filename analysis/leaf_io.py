"""Shared leaf-map reader and independent sample checks."""

import numpy as np
from scipy import sparse


def key(g):
    def visit(v, p):
        kids = sorted((visit(u, v) for u in g[v] if u != p), key=lambda x: (len(x), x))
        return "1" + "".join(kids) + "0"

    # Diameter midpoint(s) via two breadth-first searches.
    def far(v):
        q = [v]
        parent = {v: None}
        for a in q:
            for b in g[a]:
                if b not in parent:
                    q.append(b)
                    parent[b] = a
        return q[-1], parent

    v, par = far(far(0)[0])
    path = []
    while v is not None:
        path.append(v)
        v = par[v]
    return min(
        int(visit(x, None), 2)
        for x in {path[len(path) // 2], path[(len(path) - 1) // 2]}
    )


def parse(line):
    n, edges = line.strip().split(";")[-2:]
    g = [set() for _ in range(int(n))]
    for edge in edges.split(","):
        a, b = map(int, edge.split("-"))
        g[a].add(b)
        g[b].add(a)
    return g


def brute(g):
    result = set()
    for v in range(len(g)):
        if len(g[v]) != 1:
            continue
        p = next(iter(g[v]))
        g[p].remove(v)
        for u in range(len(g)):
            if u == v:
                continue
            g[v] = {u}
            g[u].add(v)
            result.add(key(g))
            g[u].remove(v)
        g[v] = {p}
        g[p].add(v)
    result.remove(key(g))
    return result


def load(n, total, trees, binary):
    raw = np.fromfile(binary, dtype="<i8")
    starts = []
    i = 0
    while i < len(raw):
        starts.append(i)
        i += 6 + raw[i + 5]
    assert i == len(raw) and len(starts) == total
    starts = np.array(starts)
    starts = starts[raw[starts].argsort()]
    info = raw[starts[:, None] + np.arange(6)]
    keys = info[:, 0]
    assert np.all(np.diff(keys) > 0)
    assert all(int(k).bit_length() == 2 * n for k in keys)
    with trees.open() as f:
        for i, line in enumerate(f):
            if i % 2003:
                continue
            g = parse(line)
            j = np.searchsorted(keys, key(g))
            pos = starts[j] + 6
            assert keys[j] == key(g) and brute(g) == set(raw[pos : pos + info[j, 5]])
    d = info[:, 5]
    src = np.repeat(np.arange(total), d)
    near = raw[(starts + 6 - np.cumsum(d) + d)[src] + np.arange(len(src))]
    idx = np.minimum(np.searchsorted(keys, near), total - 1)
    valid = keys[idx] == near
    A = sparse.csr_matrix(
        (np.ones(valid.sum(), dtype="i4"), (src[valid], idx[valid])),
        shape=(total, total),
    )
    assert (
        (A != A.T).nnz == 0
        and (not A.nnz or A.data.max() == 1)
        and not A.diagonal().any()
    )
    return info, A
