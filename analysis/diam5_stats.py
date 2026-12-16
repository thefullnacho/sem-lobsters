"""Statistics quoted in notes/diameter5.md, recomputed from a diam5.py pickle.

  python3 -B analysis/diam5_stats.py PICKLE

- totals: shapes and non-alpha shapes, 7-26
- fork table: shapes and non-alpha share by (fewer, more) fork counts, orders 20-26
- conflicting classes: shapes grouped by each side's (forks, fork-leaf total, smallest fork,
  largest fork, pendant leaves), with both statuses present
- upward moves from non-alpha shapes, on either side: a leaf onto any fork (one move per fork,
  not deduplicated), a pendant leaf at the centre, or a new one-leaf fork. Counted when the
  target is a diameter-5 shape of order <= 26; "back" when the target is alpha
- pendant-path family: shapes with a side (1,) and the rule's agreement
"""

import pickle
import sys
from collections import defaultdict

from diam5_pendant import rule

d = pickle.load(open(sys.argv[1], "rb"))


def forks(s):
    return [x for x in s if x > 0]


def norm(s):
    return tuple(sorted(s, reverse=True))


print("shapes", sum(len(a) for a, _ in d.values()), "non-alpha", sum(len(b) for _, b in d.values()))
print("per order", {n: len(b) for n, (_, b) in sorted(d.items())})

t = defaultdict(lambda: [0, 0])
for n in range(20, 27):
    allD, non = d[n]
    for A, B in allD:
        k = tuple(sorted((len(forks(A)), len(forks(B)))))
        t[k][0] += 1
        t[k][1] += (A, B) in non
for k in [(1, 1), (1, 2), (1, 3), (1, 5), (1, 8), (2, 2), (2, 6), (2, 8), (3, 7)]:
    print("forks", k, t[k][0], f"{100 * t[k][1] / t[k][0]:.1f}%")
x = [sum(v[i] for k, v in t.items() if 3 <= k[0] <= 5 and 3 <= k[1] <= 5) for i in (0, 1)]
print("forks (3..5, 3..5)", x[0], f"{100 * x[1] / x[0]:.2f}%")


def feat(s):
    f = forks(s)
    return (len(f), sum(f), min(f), max(f), len(s) - len(f))


cls = defaultdict(set)
for n, (allD, non) in d.items():
    for sh in allD:
        cls[tuple(sorted((feat(sh[0]), feat(sh[1]))))].add(sh in non)
print("conflicting classes", sum(len(v) == 2 for v in cls.values()))

tot = back = 0
for n, (allD, non) in d.items():
    for A, B in non:
        for S, T in ((A, B), (B, A)) if A != B else ((A, B),):
            f = forks(S)
            z = len(S) - len(f)
            ups = [(norm([*f[:i], f[i] + 1, *f[i + 1:]] + [0] * z), 1) for i in range(len(f))]
            ups += [(norm(f + [1] + [0] * z), 2), (norm(f + [0] * (z + 1)), 1)]
            for S2, dv in ups:
                m = n + dv
                if m in d:
                    tt = tuple(sorted((S2, T)))
                    if tt in d[m][0]:
                        tot += 1
                        back += tt not in d[m][1]
print("upward moves from non-alpha", tot, "back to alpha", back)

fam = non_f = bad = 0
for n, (allD, non) in d.items():
    for A, B in allD:
        for S, T in ((A, B), (B, A)):
            if S == (1,):
                F = tuple(x for x in T if x)
                fam += 1
                non_f += (A, B) in non
                bad += rule(F) != ((A, B) in non)
                break
print("pendant family shapes", fam, "non-alpha", non_f, "rule exceptions", bad)
