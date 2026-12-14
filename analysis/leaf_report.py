"""Report distinct leaf moves. Run beside 25.bin and 26.bin, passing the alpha archive."""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import networkx as nx
import numpy as np
from scipy import sparse
from scipy.stats import rankdata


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


def load(n, total, archive):
    raw = np.fromfile(f"{n}.bin", dtype="<i8")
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
    with (archive / "left.txt").open() as f:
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
    assert (A != A.T).nnz == 0 and A.data.max() == 1 and not A.diagonal().any()
    return info, A


def describe(tag, info, A):
    d = info[:, 5]
    diam = info[:, 1]
    inner = np.diff(A.indptr)
    graph = nx.from_scipy_sparse_array(A)
    parts = sorted(nx.connected_components(graph), key=len, reverse=True)
    blocks = list(nx.biconnected_components(graph.subgraph(parts[0])))
    print(
        tag,
        len(d),
        "edges",
        A.nnz // 2,
        "moves",
        d.sum(),
        "retention",
        round(A.nnz / d.sum(), 5),
        "components",
        len(parts),
        "largest",
        list(map(len, parts[:6])),
        "isolates",
        sum(inner == 0),
        "no exit",
        sum(inner == d),
        "max block",
        max(map(len, blocks)),
        "cuts giant",
        len(list(nx.articulation_points(graph.subgraph(parts[0])))),
    )
    i, j = sparse.triu(A, k=1).nonzero()
    assert np.max(abs(diam[i] - diam[j])) <= 1
    for k in np.unique(diam):
        mask = diam == k
        cross = ((np.minimum(diam[i], diam[j]) == k) & (diam[i] != diam[j])).sum()
        volume = min(inner[diam <= k].sum(), inner[diam > k].sum())
        out.writerow(
            [
                tag,
                k,
                mask.sum(),
                d[mask].sum(),
                inner[mask].sum(),
                cross,
                round(cross / volume, 6) if volume else "",
            ]
        )
    # Repeatedly remove vertices that have any neighbor outside the set.
    live = np.ones(len(d), dtype=np.int32)
    while live.sum():
        nxt = (A @ live == d).astype(np.int32)
        assert nxt.sum() < live.sum()
        print(tag, "next shell", live.sum() - nxt.sum())
        live = nxt
    return inner / d


def test(info, A, sat):
    # Keep status totals fixed within (diameter, leaves, max degree, max legs).
    strata = defaultdict(list)
    for i, row in enumerate(info[:, 1:5]):
        strata[tuple(row)].append(i)
    groups = [np.array(v) for v in strata.values() if 0 < sat[v].sum() < len(v)]
    rng = np.random.default_rng(261214)
    obs = int(sat @ (A @ sat) // 2)
    null = []
    x = sat.copy()
    for _ in range(199):
        for group in groups:
            x[group] = rng.permutation(sat[group])
        null.append(int(x @ (A @ x) // 2))
    print(
        "matched shuffle",
        len(groups),
        sum(map(len, groups)),
        obs,
        np.mean(null),
        min(null),
        max(null),
        np.std(null),
    )


def route(info, A, status, archive):
    # Construct one shortest route ending at a directly checkable SAT witness.
    inside = status == 2
    dist = np.zeros(len(info), int)
    live = inside.copy()
    while live.any():
        dist += live
        live = (A @ live.astype(int)) == info[:, 5]
    eligible = status == 1
    for depth in range(1, dist.max() + 1):
        eligible |= (dist == depth) & ((A @ eligible.astype(int)) > 0)
    candidates = info[eligible & (dist == dist.max()), 0]
    assert len(candidates)
    lookup = dict(zip(info[:, 0], np.where(eligible, dist, -1)))
    path = []
    g = [set() for _ in range(26)]
    stack = []
    i = 0
    for b in bin(int(candidates[0]))[2:]:
        if b == "1":
            if stack:
                g[stack[-1]].add(i)
                g[i].add(stack[-1])
            stack.append(i)
            i += 1
        else:
            stack.pop()
    for depth in range(dist.max(), -1, -1):
        k = key(g)
        assert lookup[k] == depth
        path.append(
            [int(depth), k, sorted([v, u] for v in range(26) for u in g[v] if u > v)]
        )
        if not depth:
            break
        for v in range(26):
            if len(g[v]) != 1:
                continue
            p = next(iter(g[v]))
            g[p].remove(v)
            for u in range(26):
                if u == v:
                    continue
                g[v] = {u}
                g[u].add(v)
                if lookup.get(key(g)) == depth - 1:
                    break
                g[u].remove(v)
            else:
                g[v] = {p}
                g[p].add(v)
                continue
            break
    for line in (archive / "left4.sat").open():
        if line.startswith("SAT;") and key(parse(line)) == k:
            graph = nx.Graph(path[-1][-1])
            target = nx.Graph(dict(enumerate(parse(line))))
            match = nx.algorithms.isomorphism.GraphMatcher(graph, target)
            assert match.is_isomorphic()
            lab = list(map(int, line.split(";")[2].split()))
            labels = [lab[match.mapping[v]] for v in range(26)]
            pairs = [sorted((labels[a], labels[b])) for a, b in graph.edges]
            assert sorted(labels) == list(range(26))
            assert sorted(b - a for a, b in pairs) == list(range(1, 26))
            assert max(a for a, b in pairs) < min(b for a, b in pairs)
            with open("leaf-route.json", "w") as f:
                json.dump({"path": path, "labels": labels}, f)
                f.write("\n")
            return
    raise ValueError("Missing final labeling")


base = Path(sys.argv[1])
with open("leaf-layers.csv", "w") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(
        [
            "group",
            "diameter",
            "trees",
            "all_moves",
            "internal_moves",
            "edges_to_next_diameter",
            "cut_conductance",
        ]
    )
    for n, total in [(25, 52174), (26, 93030)]:
        archive = base / f"full{n}"
        info, A = load(n, total, archive)
        describe(f"left{n}", info, A)
    status = np.zeros(len(info), dtype=int)
    seconds = np.zeros(len(info))
    for line in (archive / "left4.sat").open():
        k = key(parse(line))
        j = np.searchsorted(info[:, 0], k)
        assert info[j, 0] == k and status[j] == 0
        state, t, *_ = line.split(";")
        seconds[j] = float(t)
        status[j] = {"SAT": 1, "UNSAT": 2}[state]
    assert list(np.bincount(status)) == [20879, 13910, 58241]
    route(info, A, status, archive)
    m = status == 2
    retention = describe("nonalpha26", info[m], A[m][:, m])
    s = status > 0
    with open("leaf-time.csv", "w") as timing:
        rows = csv.writer(timing, lineterminator="\n")
        rows.writerow(["group", "lower", "trees", "median", "p90", "p99", "nonalpha"])
        # Second comparison needs only the list handed to SAT, before solving.
        before = np.asarray(A @ s.astype(int))[s] / info[s, 5]
        for label, frac, target in [("nonalpha", retention, m), ("handoff", before, s)]:
            for lo, hi in zip([0, 0.25, 0.5, 0.75, 1], [0.25, 0.5, 0.75, 1, 1.01]):
                band = (frac >= lo) & (frac < hi)
                times = seconds[target][band]
                if len(times):
                    rows.writerow(
                        [
                            label,
                            lo,
                            len(times),
                            *np.round(np.percentile(times, [50, 90, 99]), 2),
                            sum(m[target][band]),
                        ]
                    )
    test(info[s], A[s][:, s], (status[s] == 2).astype(int))

# Within comparable groups, is SAT slower near the boundary?
bins = defaultdict(list)
for i, row in enumerate(info[m, 1:5]):
    bins[tuple(row)].append(i)
sign = []
for ids in bins.values():
    if len(ids) < 10:
        continue
    a, b = rankdata(retention[ids]), rankdata(seconds[m][ids])
    if np.ptp(a) == 0 or np.ptp(b) == 0:
        continue
    sign.append((len(ids), np.corrcoef(a, b)[0, 1]))
print(
    "within strata",
    len(sign),
    sum(n for n, r in sign),
    sum(r < 0 for n, r in sign),
    np.median([r for n, r in sign]),
    np.average([r for n, r in sign], weights=[n for n, r in sign]),
)
