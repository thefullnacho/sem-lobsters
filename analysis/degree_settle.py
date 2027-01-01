"""degree_block.py with three sound additions, for the degree pairs its 60 s cap left undecided.

usage: degree_settle.py SECONDS WORKERS < N.keys-style lines > out     (same output format)
1. Exact total sum (degree_sum.py) first; BLOCKED there needs no solver.
2. The total-sum equation as a layered automaton over positions. Each class is shifted by its most
   common degree, which changes the total by a constant, so most vertices drop out.
3. Mirror break. s -> size-1-s on both classes sends edge sum c to m-1-c and keeps the degree lists,
   so we may require degree(position 0) >= degree(last position) in the first class with two degrees.
The base matrix encoding is rewritten here with plain counters. Every OPEN witness is checked.
"""
import multiprocessing as mp
import sys
import time
from collections import Counter
from threading import Timer

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

from degree_sum import sum_blocked


def decide(A, B, seconds, solver="g4", hub=None):
    """hub: put the unique largest degree of A at this position, in place of the mirror break."""
    if sum_blocked(A, B):
        return "BLOCKED"
    a, b = len(A), len(B)
    m = a + b - 1
    top = 0
    cl = []

    def new():
        nonlocal top
        top += 1
        return top
    x = {(u, h): new() for u in range(a) for h in range(b)}
    for c in range(m):
        diag = [x[u, c - u] for u in range(a) if 0 <= c - u < b]
        cl.append(diag)
        cl.extend([-p, -q] for i, p in enumerate(diag) for q in diag[:i])
    z = []
    for degs, line in ((A, lambda i: [x[i, h] for h in range(b)]), (B, lambda i: [x[u, i] for u in range(a)])):
        cnt = Counter(degs)
        zz = [{d: new() for d in cnt} for _ in degs]
        for i, row in enumerate(zz):
            cl.append(list(row.values()))
            cl.extend([-row[d], -row[e]] for d in row for e in row if d < e)
            lits = line(i)
            # c[j][k]: at least k of the first j cells; both directions, so the count is exact
            K = min(max(cnt) + 1, len(lits))
            prev = []
            for j, p in enumerate(lits):
                cur = [new() for _ in range(min(j + 1, K))]
                for k, v in enumerate(cur):
                    old = prev[k] if k < len(prev) else None
                    low = prev[k - 1] if k else None
                    if old:
                        cl.append([-old, v])
                    cl.append([-p, v] + ([-low] if low else []))
                    cl.append([-v, p] + ([old] if old else []))
                    if low:
                        cl.append([-v, low] + ([old] if old else []))
                prev = cur
            for d, v in row.items():
                cl.append([-v, prev[d - 1]])
                if d < len(prev):
                    cl.append([-v, -prev[d]])
        for d, k in cnt.items():
            enc = CardEnc.equals(lits=[r[d] for r in zz], bound=k, top_id=top, encoding=EncType.seqcounter)
            top = max(top, enc.nv)
            cl.extend(enc.clauses)
        z.append(zz)
    target = m * (m - 1) // 2
    layers = []
    for degs, zz in zip((A, B), z):
        base = Counter(degs).most_common(1)[0][0]
        target -= base * len(degs) * (len(degs) - 1) // 2
        layers += [{d: ((d - base) * i, v) for d, v in row.items()} for i, row in enumerate(zz)]
    fwd = [{0}]
    for row in layers:
        fwd.append({s + w for s in fwd[-1] for w, _ in row.values()})
    good = {target} & fwd[-1]
    live = [good]
    for i in range(len(layers) - 1, -1, -1):
        live.append({s for s in fwd[i] if any(s + w in live[-1] for w, _ in layers[i].values())})
    live.reverse()
    if not live[0]:
        return "BLOCKED"
    st = [{s: new() for s in l} for l in live]
    cl.append([st[0][0]])
    for i, row in enumerate(layers):
        for s, v in st[i].items():
            for w, zv in row.values():
                cl.append([-v, -zv] + ([st[i + 1][s + w]] if s + w in st[i + 1] else []))
    if hub is not None:
        assert A.count(A[0]) == 1
        cl.append([z[0][hub][A[0]]])
    for zz in z if hub is None else []:
        if len(zz[0]) > 1:
            cl.extend([-zz[0][d], -zz[-1][e]] for d in zz[0] for e in zz[0] if d < e)
            break
    with Solver(name=solver, bootstrap_with=cl) as s:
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
    keys = []
    for l in sys.stdin:
        k = l.strip().split(";")[-1]
        keys.append(tuple(tuple(map(int, s.split(","))) for s in k.split("|")))
    with mp.Pool(workers) as pool:
        for out in pool.imap_unordered(work, [(k, seconds) for k in keys]):
            print(out, flush=True)


if __name__ == "__main__":
    main()
