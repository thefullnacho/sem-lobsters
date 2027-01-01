"""usage: crowding_count.py MEAS KEYS   Count trees the split crowding rule (crowding.py) decides."""
import math
import sys
from collections import Counter

from crowding import rule, split_one
from degree_block import key

ans, hit = {}, {}
for l in open(sys.argv[2]):
    o, _, _, k = l.strip().split(";")
    A, B = (tuple(map(int, s.split(","))) for s in k.split("|"))
    ans[A, B], hit[A, B] = o, rule(A, B, split_one)
c = Counter()
res = []
for l in open(sys.argv[1]):
    p = l.split(";")
    k = key(l)
    if p[0] == "SAT":
        c["alpha"] += 1
        if hit[k]:
            sys.exit("UNSOUND: alpha tree " + l)
    elif p[1] == "search":
        res.append((int(p[2]), hit[k]))
        c["sieve"] += ans[k] == "BLOCKED"
    else:
        c[p[1]] += 1
        c[p[1] + " by crowding"] += hit[k]
        c["cert and not crowding"] += not hit[k]
res.sort(key=lambda r: -r[0])
top = res[:math.ceil(len(res) / 100)]
r = sum(h for _, h in res)
na = len(res) + sum(c[x] for x in ("diam4", "pendant", "parity", "sum"))
print(f"{key(l) and p[6]}: residue {len(res)}, crowding {r} ({r / len(res):.4f}), sieve {c['sieve']}, top-1% {sum(h for _, h in top) / len(top):.3f}, "
      f"all rules together {(na - len(res) + r)}/{na} = {(na - len(res) + r) / na:.4f}, {dict(c)}")
