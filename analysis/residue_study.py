"""Does the remaining difficulty of proving non-alpha get more structurally predictable with order?

Frozen with notes/predictions-residue.md. Do not change this file after the freeze commit.
Any later change is a new study with its own freeze.

  residue_study.py MEASURED_DIR

MEASURED_DIR holds N.meas for N = 22..27 (residue_measure.py output). Each file covers every tree
of order N that is a candidate for non-alpha (the complete non-alpha list at 25-27, the candidate
set at 22-24). Only UNSAT rows are used, so N.meas must contain no T rows.

Definitions, per order N:
  non-alpha set      UNSAT rows
  certified          UNSAT rows decided with no search (reason parity, diam4, pendant or sum)
  residue            UNSAT rows decided by search
  hardness           y = log10(1 + conflicts), residue only
  features           the 8 structural numbers in FEATURES below, computed from the tree alone

Measures:
  M1 rho_N   train ordinary least squares (standardized features plus intercept) on the order N-1
             residue, predict the order N residue, and take the Spearman correlation of
             prediction with y. N = 23..27.
  M2 c_N     share of the residue's total conflicts in its hardest 1% of trees (ceil of 1%).
             N = 22..27.
  M3 k_N     certified / non-alpha set, by count. N = 22..27.

Forecasts and hit rules are in notes/predictions-residue.md; this script prints the measures and
the verdicts.
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from branch_effort import features as legs_same

ORDERS = range(22, 28)
FEATURES = ("leaves", "internal", "max_degree", "diameter", "legs", "same", "branch_vertices", "forks")


def graph(n, spec):
    g = [[] for _ in range(n)]
    for e in spec.split(","):
        a, b = map(int, e.split("-"))
        g[a].append(b)
        g[b].append(a)
    return g


def diameter(g):
    def bfs(s):
        d = [-1] * len(g)
        d[s], q = 0, [s]
        for x in q:
            for y in g[x]:
                if d[y] < 0:
                    d[y] = d[x] + 1
                    q.append(y)
        return d

    d = bfs(0)
    return max(bfs(d.index(max(d))))


def feats(n, spec):
    g = graph(n, spec)
    deg = [len(a) for a in g]
    same, legs = legs_same(f"{n};{spec}")
    forks = max(sum(1 for u in g[v] if deg[u] > 1 and all(deg[w] == 1 for w in g[u] if w != v))
                for v in range(n))
    return [sum(d == 1 for d in deg), sum(d > 1 for d in deg), max(deg), diameter(g), legs, same,
            sum(d >= 3 for d in deg), forks]


def load(path):
    rows = []
    for line in open(path):
        out, reason, conf, _dec, _prop, _sec, n, spec = line.strip().split(";")
        assert out in ("SAT", "UNSAT"), f"{path}: undecided row {line.strip()}"
        rows.append((out, reason, int(conf), int(n), spec))
    return rows


def main():
    d = Path(sys.argv[1])
    data = {}
    for n in ORDERS:
        rows = [r for r in load(d / f"{n}.meas") if r[0] == "UNSAT"]
        res = [r for r in rows if r[1] == "search"]
        X = np.array([feats(r[3], r[4]) for r in res], dtype=float)
        y = np.log10(1 + np.array([r[2] for r in res], dtype=float))
        conf = np.sort(np.array([r[2] for r in res], dtype=float))[::-1]
        top = math.ceil(0.01 * len(conf))
        data[n] = dict(nonalpha=len(rows), certified=len(rows) - len(res), X=X, y=y,
                       c=conf[:top].sum() / conf.sum(), k=(len(rows) - len(res)) / len(rows))
        print(f"order {n}: non-alpha {len(rows)}, certified {len(rows) - len(res)} (k={data[n]['k']:.4f}), "
              f"residue {len(res)}, top-1% conflict share c={data[n]['c']:.4f}, "
              f"median conflicts {int(np.median(conf))}")
    rho = {}
    for n in ORDERS[1:]:
        tr = data[n - 1]
        mu, sd = tr["X"].mean(0), tr["X"].std(0)
        sd[sd == 0] = 1
        A = np.column_stack([np.ones(len(tr["y"])), (tr["X"] - mu) / sd])
        coef, *_ = np.linalg.lstsq(A, tr["y"], rcond=None)
        te = data[n]
        pred = np.column_stack([np.ones(len(te["y"])), (te["X"] - mu) / sd]) @ coef
        rho[n] = spearmanr(pred, te["y"]).statistic
        print(f"M1 train {n - 1} -> test {n}: rho = {rho[n]:.4f}")
    ns = list(ORDERS)
    t1 = spearmanr(list(rho), [rho[n] for n in rho]).statistic
    first, last = ns[0], ns[-1]
    f1 = rho[last] > rho[first + 1] and t1 >= 0.7
    t2 = spearmanr(ns, [data[n]["c"] for n in ns]).statistic
    f2 = data[last]["c"] > data[first]["c"] and t2 >= 0.7
    f3 = all(data[a]["k"] > data[b]["k"] for a, b in zip(ns, ns[1:])) and data[last]["k"] < 0.10
    print(f"F1 predictability rises: trend {t1:.3f}, rho{last} {rho[last]:.4f} vs rho{first + 1} {rho[first + 1]:.4f} -> "
          f"{'hit' if f1 else 'miss'}")
    print(f"F2 concentration rises: trend {t2:.3f}, c{last} {data[last]['c']:.4f} vs c{first} {data[first]['c']:.4f} -> "
          f"{'hit' if f2 else 'miss'}")
    print(f"F3 certified share falls at every step and ends under 10%: {[round(data[n]['k'], 4) for n in ns]} -> "
          f"{'hit' if f3 else 'miss'}")


if __name__ == "__main__":
    main()
