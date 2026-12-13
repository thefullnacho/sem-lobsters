"""Validate every emitted labeling, then report paired and held-out results."""

from collections import Counter
from pathlib import Path

import numpy as np

groups = np.loadtxt("groups", int)
counts = np.array(
    [
        np.loadtxt(f"counts{s}", dtype=np.int64).reshape(-1, 2, 6)
        for s in (87000000, 88000000)
    ]
)
if len(groups) != 3000 or counts.shape != (2, 3000, 2, 6):
    raise ValueError("missing pairs")
if np.any(counts[:, :, 0, 4] * (groups[:, 2] + 1) != counts[:, :, 1, 4] * groups[:, 1]):
    raise ValueError("wrong leaf factor")
print(
    "leaves donor receiver pairs | eligible viable allocations shortages (original, moved)"
)
for level in np.unique(groups, axis=0):
    mask = (groups == level).all(1)
    if mask.sum() != 200:
        raise ValueError("unequal group sizes")
    s = counts[:, mask].sum((0, 1))
    print(*level, int(mask.sum()), *s[:, [1, 2, 3, 5]].T.flatten())
for label, d in (("A", counts[0]), ("B", counts[1]), ("pooled", counts.sum(0))):
    s = d.sum(0)
    print(label, "original, moved", s[:, [1, 2, 3, 5]].T.tolist())
    print(
        "shortage pct", 100 * s[:, 5] / s[:, 1], "viable pct", 100 * s[:, 2] / s[:, 1]
    )
print("viable per pair below/equal/above original")
v = counts[:, :, :, 2].sum(0)
print(*(int((np.sign(v[:, 1] - v[:, 0]) == x).sum()) for x in (-1, 0, 1)))


def compare(directory, name, seeds, expected):
    trees = (directory / name).read_text().splitlines()
    if len(trees) != expected:
        raise ValueError(name)
    leaves = np.array(
        [
            sum(d == 1 for d in Counter(t[3:].replace("-", ",").split(",")).values())
            for t in trees
        ]
    )
    runs = np.zeros((3, len(seeds), expected, 3), dtype=np.int64)
    print(name, "mode seed solved draws thread_seconds")
    for m in range(3):
        for j, seed in enumerate(seeds):
            rows = (directory / f"run.{seed}.{m}").read_text().splitlines()
            for i, (row, t) in enumerate(zip(rows, trees, strict=True)):
                n, e, f, d, _, ns = row.split(";")
                if n + ";" + e != t:
                    raise ValueError("different input")
                if f:
                    z = list(map(int, f.split(",")))
                    sums = sorted(
                        sum(z[int(k)] for k in edge.split("-")) for edge in e.split(",")
                    )
                    if sorted(z) != list(range(1, 26)) or sums != list(
                        range(sums[0], sums[0] + 24)
                    ):
                        raise ValueError((m, seed, i))
                elif int(d) != 16384:
                    raise ValueError("miss before cap")
                runs[m, j, i] = bool(f), int(d), int(ns)
            ok, draw, ns = runs[m, j].sum(0)
            print(m, seed, ok, draw, round(ns / 1e9, 6))
        ok, draw, ns = runs[m].sum((0, 1))
        print(
            "total",
            m,
            ok,
            draw,
            round(ns / 1e9, 6),
            "trees missed on all seeds",
            int((runs[m, :, :, 0].sum(0) == 0).sum()),
        )
    print("leaves, trees, hits per mode across seeds")
    for k in np.unique(leaves):
        print(k, int((leaves == k).sum()), *runs[:, :, leaves == k, 0].sum((1, 2)))
    # Compare the two guides on the same tree and seed.
    a, b = runs[1:, :, :, 0].astype(bool)
    print("gained, lost", int((~a & b).sum()), int((a & ~b).sum()))


compare(Path("."), "fresh", [41, 73, 107, 149, 193], 12000)
compare(Path("second"), "confirm", [401, 719, 991], 25000)
