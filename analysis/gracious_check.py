"""Check every gracious witness against the original edge lists. No solver imports."""

import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from leaf_io import key, parse


def verify(k, n, labels):
    assert len(labels) == n and sorted(labels) == list(range(n))
    stack = []
    edges = []
    t = 0
    for b in bin(k)[2:]:
        if b == "1":
            if stack:
                edges.append((stack[-1], t))
            stack.append(t)
            t += 1
        else:
            stack.pop()
    assert not stack and t == n and len(edges) == n - 1
    pairs = [sorted((labels[a], labels[b])) for a, b in edges]
    low = {a for a, b in pairs}
    high = {b for a, b in pairs}
    assert not low & high and len(low) + len(high) == n
    assert sorted(b - a for a, b in pairs) == list(range(1, n))
    odd = [2 * x - int(x in high) for x in labels]
    assert min(odd) == 0 and max(odd) == 2 * n - 3 and len(set(odd)) == n
    assert sorted(abs(odd[a] - odd[b]) for a, b in edges) == list(
        range(1, 2 * n - 2, 2)
    )
    # Number of low labels on the wrong side of the alpha threshold.
    swaps = sum(x >= len(low) for x in low)
    # Sufficient SEM conversion: reflect one class in its own range.
    sem = None
    for group in [low, high]:
        c = min(group) + max(group)
        if all(c - x in group for x in group):
            sem = [1 + (c - x if x in group else x) for x in labels]
            assert sorted(sem) == list(range(1, n + 1))
            sums = sorted(sem[a] + sem[b] for a, b in edges)
            assert sums == list(range(sums[0], sums[0] + n - 1))
            break
    return odd, swaps, sem


def inputs(n, base):
    if n == 25:
        with (base / "full25/non25.txt").open() as f:
            yield from f
    elif n == 26:
        with (base / "full26/left4.sat").open() as f:
            for line in f:
                if line.startswith("UNSAT;"):
                    yield line
    else:
        with (base / "full27/S_stage2.txt").open() as f:
            yield from f


def collect(n, base, folder, report, examples):
    data = np.fromfile(folder / f"{n}.meta", dtype="<i8").reshape(-1, 7)
    expected = {key(parse(line)) for line in inputs(n, base)}
    assert len(expected) == len(data) == {25: 36903, 26: 58241, 27: 169832}[n]
    assert set(data[:, 0]) == expected
    depth = dict(zip(data[:, 0], data[:, 6]))
    solved = {}
    pending = expected
    cost = Counter()
    for j, suffix in enumerate(["out", "retry.out", "last.out"]):
        if not pending:
            break
        seen = set()
        for row in (folder / f"{n}.{suffix}").read_text().splitlines():
            k, c, s = row.split(";")
            k = int(k)
            assert k in pending and k not in seen
            seen.add(k)
            cost[k] += int(c)
            if s == "-":
                continue
            labels = list(map(int, s.split()))
            odd, swaps, sem = verify(k, n, labels)
            if n < 27:
                assert swaps > 0
            solved[k] = (labels, j, swaps, sem is not None)
            if depth[k] == data[:, 6].max():
                examples.writerow([n, k, depth[k], swaps, s, " ".join(map(str, odd))])
        assert seen == pending
        pending = expected - solved.keys()
    assert not pending
    with (folder / f"{n}.gracious").open("wb") as out:
        for k in sorted(solved):
            out.write(k.to_bytes(8, "little") + bytes(solved[k][0]))
    for d in [0, *sorted(set(depth.values()))]:
        keys = [k for k in solved if not d or depth[k] == d]
        stages = Counter(solved[k][1] for k in keys)
        swaps = Counter(solved[k][2] for k in keys)
        report.writerow(
            [
                n,
                d or "all",
                len(keys),
                stages[0],
                stages[1],
                stages[2],
                int(np.median([cost[k] for k in keys])),
                sum(solved[k][3] for k in keys),
                *[swaps[i] for i in range(8)],
            ]
        )
        assert max(swaps) < 8
    print(n, len(solved), "verified", flush=True)


if __name__ == "__main__":
    base, folder = map(Path, sys.argv[1:])
    with (
        (folder / "depth.csv").open("w") as report,
        (folder / "deepest.csv").open("w") as examples,
    ):
        r = csv.writer(report, lineterminator="\n")
        e = csv.writer(examples, lineterminator="\n")
        r.writerow(
            ["order", "depth", "checked", "first", "retry", "last", "median_calls", "sem_reflection", "swaps0", "swaps1", "swaps2", "swaps3", "swaps4", "swaps5", "swaps6", "swaps7"]
        )
        e.writerow(["order", "key", "depth", "swaps", "gracious", "odd"])
        for n in [25, 26, 27]:
            collect(n, base, folder, r, e)
