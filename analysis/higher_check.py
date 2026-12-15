"""Independent audit of the order 17+ deficit/inversion pairs.

Usage: python3 -B analysis/higher_check.py WORK ARCHIVE ORDER...
WORK holds ORDER.def (key deficit) and ORDER.pairs (key deficit inversions labels...);
ARCHIVE holds ORDER.input (the archived non-alpha trees, one per line).

Checks every saved labeling with code shared by nothing in the solver: decode the key,
re-encode it, then gracious validity and a direct pair count of low-over-high inversions.
Optimality of each minimum still rests on the exhaustive search.
"""

import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

from gracious_gap import check, decode
from leaf_io import key, parse

work, archive = map(Path, sys.argv[1:3])
for n in map(int, sys.argv[3:]):
    keys = [key(parse(s)) for s in (archive / f"{n}.input").read_text().splitlines()]
    defs = {}
    for line in (work / f"{n}.def").read_text().splitlines():
        k, d = map(int, line.split())
        defs[k] = d
    rows = {}
    for line in (work / f"{n}.pairs").read_text().splitlines():
        k, d, inv, *f = map(int, line.split())
        assert k not in rows and defs[k] == d and d > 0 and len(f) == n
        check(k, n, f)
        edges = decode(k, n)
        # Side of each vertex by depth parity; the root side is the low side or not.
        depth = [0] * n
        for a, b in edges:
            depth[b] = depth[a] + 1
        a, b = edges[0]
        par = depth[a if f[a] < f[b] else b] % 2
        lows = [f[v] for v in range(n) if depth[v] % 2 == par]
        highs = [f[v] for v in range(n) if depth[v] % 2 != par]
        assert all(min(f[a], f[b]) in lows for a, b in edges)
        assert sum(x > y for x in lows for y in highs) == inv
        rows[k] = (d, inv)
    assert len(keys) == len(set(keys)) == len(defs) == len(rows) and set(keys) == set(rows)
    table = Counter(rows.values())
    by = Counter()
    for (d1, i1), (d2, i2) in combinations(rows.values(), 2):
        if d1 == d2:
            continue
        if d1 > d2:
            d1, i1, d2, i2 = d2, i2, d1, i1
        by["higher" if i2 > i1 else "tie" if i2 == i1 else "reversal"] += 1
    print(n, len(rows), dict(sorted(table.items())), dict(by), flush=True)
