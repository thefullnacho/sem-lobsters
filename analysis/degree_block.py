"""Degree-only alpha obstruction: every top-j edge sum at once, with distinct labels.

Frozen with notes/predictions-degree.md. Do not change this file after the freeze commit.

usage: degree_block.py SECONDS WORKERS < rows > out
Each input line ends in "n;a-b,...". Output, one line per distinct key: outcome;seconds;n;key
  outcome   BLOCKED (proved UNSAT), OPEN (a witness exists, checked), T (time cap)
  key       class degree sequences "d,d,..|d,d,..", each descending, the larger tuple first

Let T have classes L (a vertices) and H (b vertices), m = a+b-1 edges. In an alpha-labeling with L
low put s(v) = f(v) on L and s(v) = m - f(v) on H. L takes 0..a-1, H takes 0..b-1, and the edge with
difference d has s(u)+s(y) = m-d, so the edge values s(u)+s(y) are 0..m-1 once each. Forget which
vertex is joined to which and keep only the degrees. What is left is a 0/1 matrix, rows 0..a-1 and
columns 0..b-1, with
  - exactly one 1 on each antidiagonal u+h = c, c = 0..m-1;
  - row sums that are the degrees of L in some order, column sums those of H in some order.
If no such matrix exists, T has no alpha-labeling. The matrix need not be a tree, so OPEN says nothing.
Swapping the classes transposes the matrix, so the key does not depend on which class is low.
"""
import multiprocessing as mp
import sys
import time
from collections import Counter
from threading import Timer

from pysat.card import CardEnc, EncType, ITotalizer
from pysat.solvers import Solver


def key(line):
    p = line.strip().split(";")
    n = int(p[-2])
    adj = [[] for _ in range(n)]
    for e in p[-1].split(","):
        u, v = map(int, e.split("-"))
        adj[u].append(v)
        adj[v].append(u)
    side = {0: 0}
    st = [0]
    while st:
        v = st.pop()
        for w in adj[v]:
            if w not in side:
                side[w] = 1 - side[v]
                st.append(w)
    cls = [tuple(sorted((len(adj[v]) for v in range(n) if side[v] == s), reverse=True)) for s in (0, 1)]
    return tuple(sorted(cls, reverse=True))


def decide(A, B, seconds):
    a, b = len(A), len(B)
    m = a + b - 1
    assert sum(A) == sum(B) == m
    x = {}
    top = 0
    for u in range(a):
        for h in range(b):
            top += 1
            x[u, h] = top
    clauses = []

    def exactly(lits, k):
        nonlocal top
        enc = CardEnc.equals(lits=lits, bound=k, top_id=top, encoding=EncType.seqcounter)
        top = max(top, enc.nv)
        clauses.extend(enc.clauses)

    for c in range(m):
        diag = [x[u, c - u] for u in range(a) if 0 <= c - u < b]
        clauses.append(diag)
        clauses.extend([-p, -q] for i, p in enumerate(diag) for q in diag[:i])
    for degs, line in ((A, lambda i: [x[i, h] for h in range(b)]), (B, lambda i: [x[u, i] for u in range(a)])):
        cnt = Counter(degs)
        z = {}
        for i in range(len(degs)):
            for d in cnt:
                top += 1
                z[i, d] = top
            clauses.append([z[i, d] for d in cnt])
            clauses.extend([-z[i, d], -z[i, e]] for d in cnt for e in cnt if d < e)
            lits = line(i)
            big = min(max(cnt), len(lits) - 1)
            with ITotalizer(lits=lits, ubound=big, top_id=top) as t:
                top = max(top, t.top_id)
                clauses.extend(t.cnf.clauses)
                r = list(t.rhs)
            # the totalizer only forces r[k] when the sum is > k, which gives the upper bounds; since
            # all row sums total m and the chosen degrees total m, upper bounds alone force equality
            for d in cnt:
                if d < len(lits):
                    clauses.append([-z[i, d], -r[d]])
        for d, k in cnt.items():
            exactly([z[i, d] for i in range(len(degs))], k)
    with Solver(name="g4", bootstrap_with=clauses) as s:
        timer = Timer(seconds, s.interrupt)
        timer.start()
        res = s.solve_limited(expect_interrupt=True)
        timer.cancel()
        if res is None:
            return "T"
        if not res:
            return "BLOCKED"
        on = {l for l in s.get_model() if l > 0}
    M = [p for p, v in x.items() if v in on]
    assert sorted(u + h for u, h in M) == list(range(m))
    for degs, ax in ((A, 0), (B, 1)):
        c = Counter(p[ax] for p in M)
        assert tuple(sorted((c[i] for i in range(len(degs))), reverse=True)) == degs
    return "OPEN"


def work(job):
    (A, B), seconds = job
    t = time.time()
    r = decide(A, B, seconds)
    return f"{r};{time.time() - t:.3f};{len(A) + len(B)};{','.join(map(str, A))}|{','.join(map(str, B))}"


def main():
    seconds, workers = float(sys.argv[1]), int(sys.argv[2])
    keys = sorted({key(l) for l in sys.stdin if l.strip()})
    with mp.Pool(workers) as pool:
        for out in pool.imap_unordered(work, [(k, seconds) for k in keys]):
            print(out, flush=True)


if __name__ == "__main__":
    main()
