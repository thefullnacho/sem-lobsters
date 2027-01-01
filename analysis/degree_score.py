"""Score notes/predictions-degree.md. Frozen with it; do not change after the freeze commit.

usage: degree_score.py MEASDIR KEYDIR ORDER [ORDER ...]
MEASDIR/N.meas is residue_measure.py output, KEYDIR/N.keys is degree_block.py output for all its rows.
"""
import math
import sys
from statistics import median

from degree_block import key

B = {}
TOP = {}
MED = []
orders = [int(x) for x in sys.argv[3:]]
for n in orders:
    ans = {}
    for l in open(f"{sys.argv[2]}/{n}.keys"):
        o, _, _, k = l.strip().split(";")
        ans[tuple(tuple(map(int, s.split(","))) for s in k.split("|"))] = o
    res, cert, sat, caps = [], [], 0, 0
    for l in open(f"{sys.argv[1]}/{n}.meas"):
        p = l.split(";")
        o = ans[key(l)]
        if p[0] == "SAT":
            assert o != "BLOCKED", ("alpha tree blocked", l)
            sat += 1
        elif p[0] == "UNSAT" and p[1] == "search":
            res.append((int(p[2]), o == "BLOCKED"))
            caps += o == "T"
        elif p[0] == "UNSAT":
            cert.append(o == "BLOCKED")
        else:
            sys.exit(f"undecided row at {n}")
    res.sort(key=lambda r: -r[0])
    top = res[:math.ceil(0.01 * len(res))]
    B[n] = sum(b for _, b in res) / len(res)
    TOP[n] = sum(b for _, b in top) / len(top)
    mb = [c for c, b in res if b]
    mo = [c for c, b in res if not b]
    MED.append(bool(mb) and bool(mo) and median(mb) < median(mo))
    print(f"order {n}: residue {len(res)}, blocked {sum(b for _, b in res)} (share {B[n]:.4f}), "
          f"capped {caps}, top-1% share {TOP[n]:.4f}, certified blocked {sum(cert)}/{len(cert)}, "
          f"alpha rows checked {sat}, median conflicts blocked {median(mb) if mb else None} open {median(mo) if mo else None}, "
          f"keys {len(ans)}")
if orders == list(range(22, 29)):
    print("H1 blocked share at 28 >= 0.25:", "hit" if B[28] >= 0.25 else "miss")
    print("H2 blocked share at 28 >= share at 22:", "hit" if B[28] >= B[22] else "miss")
    print("H3 blocked median conflicts below open median at every order:", "hit" if all(MED) else "miss")
