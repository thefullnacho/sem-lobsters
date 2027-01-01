"""Unscored extras for notes/predictions-degree.md, fixed before any order 22-28 outcome was read.

usage: degree_extra.py MEASDIR KEYDIR ORDER [ALPHA_SAT_FILE ...]
1. Residue trees by sieve outcome, with capped (T) ones reported apart.
2. Median conflicts of blocked, open-without-capped and open-with-capped trees.
3. The same comparison inside groups with equal leaf count, maximum degree and diameter, for groups
   with at least 5 blocked and 5 open trees (T dropped): how many groups agree, tie or reverse.
4. Known alpha trees (SAT rows of ALPHA_SAT_FILE) whose degree pair was answered: none may be BLOCKED.
"""
import sys
from collections import Counter, defaultdict
from statistics import median

from degree_block import key


def shape(line):
    p = line.strip().split(";")
    adj = defaultdict(list)
    for e in p[-1].split(","):
        u, v = map(int, e.split("-"))
        adj[u].append(v)
        adj[v].append(u)

    def far(s):
        dist = {s: 0}
        q = [s]
        for x in q:
            for y in adj[x]:
                if y not in dist:
                    dist[y] = dist[x] + 1
                    q.append(y)
        return q[-1], dist[q[-1]]
    d = [len(a) for a in adj.values()]
    return d.count(1), max(d), far(far(0)[0])[1]


n = int(sys.argv[3])
ans = {}
for l in open(f"{sys.argv[2]}/{n}.keys"):
    o, _, _, k = l.strip().split(";")
    ans[tuple(tuple(map(int, s.split(","))) for s in k.split("|"))] = o
by = defaultdict(list)
groups = defaultdict(lambda: defaultdict(list))
for l in open(f"{sys.argv[1]}/{n}.meas"):
    p = l.split(";")
    if p[0] == "UNSAT" and p[1] == "search":
        o = ans[key(l)]
        by[o].append(int(p[2]))
        groups[shape(l)][o].append(int(p[2]))
med = lambda v: median(v) if v else None
print(f"order {n}: " + ", ".join(f"{o} {len(v)}" for o, v in sorted(by.items())) +
      f"; medians blocked {med(by['BLOCKED'])}, open {med(by['OPEN'])}, open+T {med(by['OPEN'] + by['T'])}")
c, w = Counter(), Counter()
for g in groups.values():
    if len(g["BLOCKED"]) >= 5 and len(g["OPEN"]) >= 5:
        b, o = median(g["BLOCKED"]), median(g["OPEN"])
        v = "blocked easier" if b < o else "reversed" if b > o else "tie"
        c[v] += 1
        w[v] += len(g["BLOCKED"]) + len(g["OPEN"])
print(f"  matched groups {dict(c)}, trees in them {dict(w)}")
seen = Counter()
for f in sys.argv[4:]:
    for l in open(f):
        if l.startswith("SAT"):
            seen[ans.get(key(l), "pair not in run")] += 1
if sys.argv[4:]:
    print(f"  known alpha trees by sieve answer {dict(seen)}", "VOID" if seen["BLOCKED"] else "ok")
