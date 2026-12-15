"""Reconcile capped order-20 deficits and compare the new pendant-path theorem."""

import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

from inversions import graph
from leaf_io import key, parse


def pendant(g):
    for c, adj in enumerate(g):
        for p in adj:
            if len(g[p]) != 2:
                continue
            (q,) = g[p] - {c}
            if len(g[q]) != 2:
                continue
            (r,) = g[q] - {p}
            if len(g[r]) != 1:
                continue
            if any(len(g[t]) != 1 for u in adj - {p} for t in g[u] - {c}):
                continue
            forks = sorted(len(g[u]) - 1 for u in adj - {p} if len(g[u]) > 1)
            if forks:
                assert len(forks) >= 3 or (len(forks) == 2 and forks[0] >= 2)
                return True
    return False


def reconcile(work, archive):
    keys = [key(parse(s)) for s in (archive / "20.input").read_text().splitlines()]
    raw = [
        tuple(map(int, s.split())) for s in (work / "20.raw").read_text().splitlines()
    ]
    assert [k for k, d in raw] == keys and len(set(keys)) == len(keys) == 3374
    # Brinkmann et al. (2012), p.172, table above "Trees with 20 vertices".
    table = {
        1: [6, 393, 943, 868, 521, 291, 144, 80, 35, 18, 7, 3, 1],
        2: [0, 1, 5, 10, 19, 14, 6, 4, 2, 1],
        3: [0, 0, 0, 0, 0, 1, 1],
    }
    left = Counter(
        {(j, d): v for d, row in table.items() for j, v in enumerate(row, 4)}
    )
    degrees = {k: max(map(len, graph(k, 20))) for k in keys}
    for k, d in raw:
        if d != -1:
            left[degrees[k], d] -= 1
    assert min(left.values()) >= 0
    with (work / "20.def").open("w") as f:
        for k, d in raw:
            if d == -1:
                (d,) = [
                    v for (j, v), count in left.items() if j == degrees[k] and count > 0
                ]
                print("by subtraction", k, degrees[k], d)
                left[degrees[k], d] -= 1
            print(k, d, file=f)
    assert not any(left.values())


def report(work, n):
    rows = []
    for line in (work / f"{n}.pairs").read_text().splitlines():
        k, d, i, *_labels = map(int, line.split())
        rows.append((d, i, pendant(graph(k, n))))
    print(n, Counter((d, i) for d, i, p in rows if p))
    print(
        "reversals by membership (smaller deficit first)",
        Counter(
            (a, b) if d < e else (b, a)
            for (d, i, a), (e, j, b) in combinations(rows, 2)
            if (d - e) * (i - j) < 0
        ),
    )


if __name__ == "__main__":
    work = Path(sys.argv[1])
    if len(sys.argv) == 3:
        reconcile(work, Path(sys.argv[2]))
    else:
        for p in sorted(work.glob("*.pairs")):
            if p.stem.isdigit():
                report(work, int(p.stem))
