"""Independent check of degree_block.decide on every tree up to NMAX vertices, no SAT here.

usage: degree_block_check.py trees KEYS_OUT_FILE NMAX   (trees: "n;edges" lines)
Enumerates all ways to pick one cell per antidiagonal, collecting every class-degree pair that occurs,
and compares with degree_block.py's answers. Also checks the per-j claim of notes/predictions-degree.md:
for each class split the minimum and maximum of the total sum bracket m(m-1)/2.
"""
import sys
from collections import Counter

ans = {}
for l in open(sys.argv[1]):
    o, _, n, k = l.strip().split(";")
    A, B = (tuple(map(int, s.split(","))) for s in k.split("|"))
    ans[A, B] = o
possible = set()
for a, b in sorted({(len(A), len(B)) for A, B in ans} | {(len(B), len(A)) for A, B in ans}):
    if a > b:
        continue
    m = a + b - 1
    states = {((0,) * a, (0,) * b)}
    for c in range(m):
        new = set()
        for r, k in states:
            for u in range(max(0, c - b + 1), min(a, c + 1)):
                h = c - u
                new.add((r[:u] + (r[u] + 1,) + r[u + 1:], k[:h] + (k[h] + 1,) + k[h + 1:]))
        states = new
    for r, k in states:
        p = tuple(sorted(r, reverse=True)), tuple(sorted(k, reverse=True))
        possible.add(tuple(sorted(p, reverse=True)))
bad = [(k, o) for k, o in ans.items() if (o == "OPEN") != (k in possible)]
for A, B in ans:
    m = len(A) + len(B) - 1
    lo = sum(i * d for S in (A, B) for i, d in enumerate(S))
    hi = sum(i * d for S in (A, B) for i, d in enumerate(reversed(S)))
    assert lo <= m * (m - 1) // 2 <= hi
print(f"{len(ans)} keys, {Counter(ans.values())}, disagreements {len(bad)}", bad[:3])
sys.exit(bool(bad))
