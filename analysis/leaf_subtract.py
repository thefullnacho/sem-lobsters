"""Order-26 sensitivity checks. No access to other orders or live solver runs."""

import csv
import sys
from collections import Counter, deque
from pathlib import Path

import numpy as np
from leaf_io import key, load, parse
from leaf_score import measure


def repeats(g):
    # Seven identical non-singleton branches fit only at sizes two and three.
    highest = 0
    for v, neighbors in enumerate(g):
        if len(neighbors) < 7:
            continue
        types = Counter()
        for u in neighbors:
            sub = g[u] - {v}
            if len(sub) == 1:
                x = next(iter(sub))
                if len(g[x]) == 1:
                    types["leg"] += 1
                elif len(g[x]) == 2 and len(g[next(iter(g[x] - {u}))]) == 1:
                    types["path3"] += 1
            elif len(sub) == 2 and all(len(g[x]) == 1 for x in sub):
                types["fork"] += 1
        highest = max(highest, max(types.values(), default=0))
    return highest


archive = Path(sys.argv[1])
info, graph = load(26, 93030, archive / "left.txt", sys.argv[2])
status = np.zeros(len(info), int)
copies = np.zeros(len(info), int)
with (archive / "left4.sat").open() as f:
    for line in f:
        g = parse(line)
        code = key(g)
        i = np.searchsorted(info[:, 0], code)
        assert info[i, 0] == code and not status[i]
        copies[i] = repeats(g)
        status[i] = {"UNSAT": 2, "SAT": 1}[line.split(";", 1)[0]]
assert np.bincount(status).tolist() == [20879, 13910, 58241]
neg = status == 2
copies = copies[neg]
info = info[neg]
A = graph[neg][:, neg]
_, diam, _, degree, arms, total = info.T
assert A.nnz == 1818348 and total.sum() == 3453443
depth = np.zeros(len(info), int)
live = np.ones(len(info), int)
while live.any():
    depth += live
    nxt = (A @ live == total).astype(int)
    assert nxt.sum() < live.sum()
    live = nxt
assert np.bincount(depth)[1:].tolist() == [55142, 2842, 232, 21, 4]
keep = (degree < 14) & (diam != 4)
rows = csv.writer(sys.stdout, lineterminator="\n")
rows.writerow(
    [
        "set",
        "trees",
        "internal",
        "moves",
        "retention_pct",
        "largest",
        "largest_pct",
        "cut",
        "exit_max",
        "alpha_max",
        "alpha_1",
        "alpha_2",
        "alpha_3",
        "alpha_4",
        "alpha_5",
    ]
)
for name, mask in [
    ("all", np.ones(len(info), dtype=bool)),
    ("degree_below_22", degree < 22),
    ("degree_below_14", degree < 14),
    ("without_diameter_4", diam != 4),
    ("below_7_repeated_branches", copies < 7),
    ("below_8_legs", arms < 8),
    ("below_6_legs", arms < 6),
    ("below_4_legs", arms < 4),
    ("both", keep),
    ("both_and_below_8_legs", keep & (arms < 8)),
    ("both_and_below_6_legs", keep & (arms < 6)),
    ("both_and_below_4_legs", keep & (arms < 4)),
]:
    result = measure(info[mask], A[mask][:, mask])
    m = result["trees"]
    print(
        name,
        "conductance at 7 and 13",
        result["conductance"].get(7),
        result["conductance"].get(13),
        file=sys.stderr,
    )
    rows.writerow(
        [
            name,
            m,
            result["internal"],
            result["moves"],
            round(100 * result["internal"] / result["moves"], 4),
            result["largest"],
            round(100 * result["largest"] / m, 4),
            "/".join(map(str, result["minimizers"])),
            len(result["shells"]),
            depth[mask].max(),
            *np.bincount(depth[mask], minlength=6)[1:],
        ]
    )
print(
    "Deepest rows (code, diameter, leaves, max degree, legs, neighbors)",
    info[depth == 5],
    file=sys.stderr,
)
print(
    "Deep shapes by legs and depth",
    [
        (k, np.bincount(depth[(arms == k) & (depth >= 4)], minlength=6)[4:].tolist())
        for k in np.unique(arms[depth >= 4])
    ],
    file=sys.stderr,
)

# Cross-check distances by breadth-first search inward from the boundary.
dist = np.zeros(len(info), int)
boundary = np.flatnonzero(np.diff(A.indptr) < total)
dist[boundary] = 1
queue = deque(boundary)
while queue:
    i = queue.popleft()
    for j in A.indices[A.indptr[i] : A.indptr[i + 1]]:
        if dist[j] == 0:
            dist[j] = dist[i] + 1
            queue.append(j)
assert np.array_equal(depth, dist)
for code, d, leaves, m, legs, _ in info[(depth >= 4) & (arms < 8)]:
    print("exception", code, d, leaves, m, legs, file=sys.stderr)
    adj = [[] for _ in range(26)]
    stack = []
    v = 0
    for bit in bin(code)[2:]:
        if bit == "1":
            if stack:
                adj[stack[-1]].append(v)
                adj[v].append(stack[-1])
            stack.append(v)
            v += 1
        else:
            stack.pop()
    print([len(x) for x in adj], adj, file=sys.stderr)
