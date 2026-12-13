"""Matched intervention on the order-25 test trees with 12 leaves.
Move one leaf between parents with two leaves each. Preserve pivot and
symmetries other than leaf permutations. Run from routing/ with solver path.
"""

import random
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
from math import gcd
from pathlib import Path

import numpy as np
from shape_features import features

rng = random.Random(25)
pairs = []
seen = set()
for raw in Path("test.trees").read_text().splitlines():
    edges = [tuple(map(int, e.split("-"))) for e in raw[3:].split(",")]
    degree = [0] * 25
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
    if degree.count(1) != 12:
        continue
    parents = defaultdict(list)
    for u, v in edges:
        if degree[u] == 1:
            parents[v].append(u)
        if degree[v] == 1:
            parents[u].append(v)

    def pivot(d):
        return min((v for v in range(25) if d[v] > 1), key=lambda v: gcd(d[v] - 1, 24))

    moves = list(permutations([v for v in parents if len(parents[v]) == 2], 2))
    if not moves:
        continue
    rng.shuffle(moves)
    original = features(raw)
    if original[0] in seen:
        continue
    for a, b in moves:
        new = degree.copy()
        new[a] -= 1
        new[b] += 1
        if pivot(new) != pivot(degree):
            continue
        leaf = parents[a][0]
        changed = "25;" + ",".join(
            f"{b}-{leaf}" if leaf in (u, v) else f"{u}-{v}" for u, v in edges
        )
        after = features(changed)
        if after[0] in seen or after[8] != original[8] or after[2] != original[2]:
            continue
        if abs(after[7] - original[7] - np.log2(1.5)) > 1e-8:
            raise ValueError("bad move")
        seen.update([original[0], after[0]])
        pairs.extend([raw, changed])
        break
print("pairs", len(pairs) // 2, flush=True)
Path("shapes/pairs.trees").write_text("\n".join(pairs) + "\n")


def run(seed):
    out = subprocess.check_output(
        [sys.argv[1], str(seed), "16384"], text=True, input="\n".join(pairs) + "\n"
    )
    draws = []
    for tree, row in zip(pairs, out.splitlines(), strict=True):
        n, e, f, d, *_ = row.split(";")
        if tree != n + ";" + e:
            raise ValueError("wrong tree")
        if f:
            labels = list(map(int, f.split(",")))
            s = sorted(
                sum(labels[int(v)] for v in edge.split("-")) for edge in e.split(",")
            )
            if sorted(labels) != list(range(1, 26)) or s != list(
                range(s[0], s[0] + 24)
            ):
                raise ValueError("invalid labeling")
        elif int(d) != 16384:
            raise ValueError("wrong cap")
        draws.append((int(d), int(bool(f))))
    return np.array(draws).reshape(-1, 2, 2)


with ThreadPoolExecutor(10) as pool:
    trials = np.array(list(pool.map(run, range(1, 11))))
print("total solved", trials[:, :, :, 1].sum(axis=(0, 1)))
print("success percentages", 100 * trials[:, :, :, 1].mean(axis=(0, 1)))
print("mean capped draws", trials[:, :, :, 0].mean(axis=(0, 1)))
print("median capped draws", np.median(trials[:, :, :, 0], axis=(0, 1)))
diff = trials[:, :, 1, 0] - trials[:, :, 0, 0]
print("mean increase by seed", diff.mean(axis=1).round(1))
print(
    "pairs slower, tied, faster by mean",
    [(np.sign(diff.mean(axis=0)) == x).sum().item() for x in [1, 0, -1]],
)
