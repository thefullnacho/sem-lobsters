"""Score notes/predictions-flat.md. Frozen with it; do not change after the freeze commit.

usage: degree_flat_score.py MEAS KEYS
MEAS is residue_measure.py output, KEYS is degree_settle.py output for all of its rows.
Exits without a verdict if a tree is undecided in MEAS, a residue pair is undecided (T), or a tree
with an alpha-labeling has a blocked pair.
"""
import math
import sys

from degree_block import key

ans = {}
for l in open(sys.argv[2]):
    o, _, _, k = l.strip().split(";")
    ans[tuple(tuple(map(int, s.split(","))) for s in k.split("|"))] = o
res, cert, alpha = [], [], 0
for l in open(sys.argv[1]):
    p = l.split(";")
    o = ans[key(l)]
    if p[0] == "SAT":
        if o == "BLOCKED":
            sys.exit("VOID: alpha tree blocked " + l)
        alpha += 1
    elif p[0] != "UNSAT":
        sys.exit("undecided tree " + l)
    elif p[1] == "search":
        if o == "T":
            sys.exit("undecided residue pair " + l)
        res.append((int(p[2]), o == "BLOCKED"))
    else:
        cert.append(o == "BLOCKED")
res.sort(key=lambda r: -r[0])
n, b = len(res), sum(x for _, x in res)
top = res[:math.ceil(0.01 * n)]
share = b / n
print(f"non-alpha {n + len(cert)}, certified {len(cert)} (blocked {sum(cert)}), residue {n}, blocked {b}, "
      f"share {share:.4f} (sampling s.e. {math.sqrt(share * (1 - share) / n):.4f}), "
      f"top-1% share {sum(x for _, x in top) / len(top):.4f} of {len(top)}, alpha rows {alpha}")
print("J1 share in [0.335, 0.365]:", "hit" if 0.335 <= share <= 0.365 else "miss")
