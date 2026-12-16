"""Frozen scorer for the leaf-side forecast (notes/predictions-leafside.md). Do not edit after the freeze.

usage: leafside_score.py MEASDIR [ORDER ...]

Reads MEASDIR/N.meas written by residue_measure.py (outcome;reason;conflicts;...;n;edges).

Definitions:
- Residue at order N: rows with outcome UNSAT and reason "search".
- One-sided: a tree whose leaves (degree-1 vertices) all lie in one class of its bipartition.
- Hardest 1%: the ceil(0.01 * |residue|) residue trees with the most conflicts. Ties are broken by
  file order (a stable sort on descending conflicts), the same rule as residue_study.py.
- s_top: share of one-sided trees in the hardest 1%. s_rest: the same share in the rest.
- r_med: median conflicts of one-sided residue trees divided by the median of the others.

Forecasts, scored for each ORDER given (default 28):
- G1: s_top >= 0.30
- G2: s_top >= 2.5 * s_rest
- G3: r_med > 1.0
"""
import math
import os
import statistics
import sys


def one_sided(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    side = [-1] * n
    side[0] = 0
    st = [0]
    while st:
        v = st.pop()
        for w in adj[v]:
            if side[w] < 0:
                side[w] = 1 - side[v]
                st.append(w)
    leaf_sides = {side[v] for v in range(n) if len(adj[v]) == 1}
    return len(leaf_sides) == 1


def score(path):
    res = []
    for line in open(path):
        p = line.rstrip("\n").split(";")
        if p[0] != "UNSAT" or p[1] != "search":
            continue
        n = int(p[6])
        edges = [tuple(map(int, e.split("-"))) for e in p[7].split(",")]
        res.append((int(p[2]), one_sided(n, edges)))
    res.sort(key=lambda x: -x[0])
    top = math.ceil(0.01 * len(res))
    s_top = sum(o for _, o in res[:top]) / top
    s_rest = sum(o for _, o in res[top:]) / (len(res) - top)
    one = [c for c, o in res if o]
    two = [c for c, o in res if not o]
    r_med = statistics.median(one) / statistics.median(two)
    return len(res), top, s_top, s_rest, r_med


def main():
    d = sys.argv[1]
    orders = [int(x) for x in sys.argv[2:]] or [28]
    for n in orders:
        size, top, s_top, s_rest, r_med = score(os.path.join(d, f"{n}.meas"))
        g1 = s_top >= 0.30
        g2 = s_top >= 2.5 * s_rest
        g3 = r_med > 1.0
        print(f"order {n}: residue {size}, top {top}, s_top {s_top:.4f}, s_rest {s_rest:.4f}, "
              f"ratio {s_top / s_rest:.2f}, r_med {r_med:.3f}")
        for name, ok in (("G1", g1), ("G2", g2), ("G3", g3)):
            print(f"  {name} {'hit' if ok else 'miss'}")


if __name__ == "__main__":
    main()
