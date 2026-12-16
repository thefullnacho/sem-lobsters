"""Exploration, not scored: does the edge-sum equation, read mod q with distinct labels, block residue trees?

usage: residue_modq.py MEASDIR [QMAX]

In an alpha-labeling the low class takes the labels 0..lam and the high class lam+1..m, each label
once. The edge values 1..m add to T = m(m+1)/2 = sum_high deg(v) f(v) - sum_low deg(v) f(v).
For a modulus q this script computes exactly which residues mod q each side's sum can take over all
bijections of its vertices to its label set (a DP over label-residue counts), and reports a tree as
blocked mod q if no pair of residues gives T mod q. That is a necessary condition, so it is sound.
alpha_sat_fast's reach pass checks the integer equation but lets labels repeat, so this can be
stronger. q = 2 is the parity lemma.

Both choices of which class is low are tried; by the complement symmetry f -> m - f they must give
the same answer, and the script asserts it. It also asserts that no tree with an alpha-labeling (SAT
rows at orders 22-24) is ever blocked.
"""
import math
import os
import sys
from functools import lru_cache


def parse(line):
    p = line.rstrip("\n").split(";")
    n = int(p[6])
    edges = [tuple(map(int, e.split("-"))) for e in p[7].split(",")]
    return p[0], p[1], int(p[2]), n, edges


def sides(n, edges):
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
    deg = [len(a) for a in adj]
    return [deg[v] for v in range(n) if side[v] == 0], [deg[v] for v in range(n) if side[v] == 1]


def residues(degs, labels, q):
    """Set of sum deg_i * f_i mod q over bijections f of degs onto labels."""
    dcount = [0] * q
    for d in degs:
        dcount[d % q] += 1
    lcount = [0] * q
    for l in labels:
        lcount[l % q] += 1
    dclasses = [(r, c) for r, c in enumerate(dcount) if c]

    @lru_cache(maxsize=None)
    def go(i, rem):
        # residue set reachable by assigning degree classes i.. to the remaining label counts rem
        if i == len(dclasses):
            return frozenset([0])
        r, c = dclasses[i]
        out = set()
        # distribute c vertices of degree residue r over label residues
        def dist(j, left, rem_l, acc):
            if j == q:
                if left == 0:
                    for s in go(i + 1, tuple(rem_l)):
                        out.add((s + acc) % q)
                return
            for k in range(min(left, rem_l[j]) + 1):
                rem_l[j] -= k
                dist(j + 1, left - k, rem_l, acc + k * r * j)
                rem_l[j] += k
        dist(0, c, list(rem), 0)
        return frozenset(out)

    return go(0, tuple(lcount))


def blocked(low, high, n, q):
    m = n - 1
    lam = len(low) - 1
    T = m * (m + 1) // 2
    rl = residues(low, range(0, lam + 1), q)
    rh = residues(high, range(lam + 1, m + 1), q)
    return not any((h - l - T) % q == 0 for h in rh for l in rl)


def main():
    d = sys.argv[1]
    qmax = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    qs = range(2, qmax + 1)
    for name in sorted(os.listdir(d)):
        if not name.endswith(".meas"):
            continue
        rows = [parse(l) for l in open(os.path.join(d, name))]
        res = [(c, low_high) for (o, r, c, n, e) in rows if o == "UNSAT" and r == "search"
               for low_high in [sides(n, e)]]
        res.sort(key=lambda x: -x[0])
        top = max(1, math.ceil(0.01 * len(res)))
        n = rows[0][3]
        line = [f"order {n}: residue {len(res)}"]
        for q in qs:
            hits = []
            for rank, (c, (low, high)) in enumerate(res):
                b1 = blocked(low, high, n, q)
                b2 = blocked(high, low, n, q)
                assert b1 == b2, (n, q, low, high)
                if b1:
                    hits.append(rank)
            intop = sum(1 for r in hits if r < top)
            line.append(f"q={q}: {len(hits)} (top1% {intop}/{top})")
        sat = [sides(n, e) for (o, r, c, n, e) in rows if o == "SAT"]
        for low, high in sat:
            for q in qs:
                assert not blocked(low, high, n, q), ("alpha tree blocked", n, q, low, high)
        line.append(f"alpha trees checked {len(sat)}")
        print("; ".join(line), flush=True)


if __name__ == "__main__":
    main()
