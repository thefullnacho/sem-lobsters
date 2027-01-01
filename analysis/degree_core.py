"""Minimal blocked degree patterns (exploration).

usage: degree_core.py WORKERS [low|high] < lines ending in ";A|B" > out
A core keeps the class sizes a, b and some required degrees per class; every other vertex is released,
meaning any degree >= 1. It is blocked if no placement exists, and minimal if releasing any one more
required vertex unblocks it. Vertices are released greedily, smallest degrees first ("low", default)
or largest first ("high"). Output: n;a;b;required A|required B;full key
"""
import multiprocessing as mp
import sys
from collections import Counter
from functools import lru_cache

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


@lru_cache(maxsize=None)
def blocked(a, b, RA, RB):
    m = a + b - 1
    top = a * b
    x = lambda u, h: u * b + h + 1
    cl = []
    for c in range(m):
        d = [x(u, c - u) for u in range(a) if 0 <= c - u < b]
        cl.append(d)
        cl.extend([-p, -q] for i, p in enumerate(d) for q in d[:i])
    for size, req, line in ((a, RA, lambda i: [x(i, h) for h in range(b)]), (b, RB, lambda i: [x(u, i) for u in range(a)])):
        cnt = Counter(req)
        zs = {d: [] for d in cnt}
        for i in range(size):
            lits = line(i)
            cl.append(lits)
            K = min(max(cnt, default=0) + 1, len(lits))
            prev = []
            if K > 1 or cnt:
                for j, p in enumerate(lits):
                    cur = list(range(top + 1, top + 1 + min(j + 1, K)))
                    top += len(cur)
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
            row = []
            for d in cnt:
                top += 1
                zs[d].append(top)
                row.append(top)
                if d > len(lits):
                    cl.append([-top])
                    continue
                cl.append([-top, prev[d - 1]])
                if d < len(prev):
                    cl.append([-top, -prev[d]])
            cl.extend([-p, -q] for i2, p in enumerate(row) for q in row[:i2])
        for d, k in cnt.items():
            e = CardEnc.equals(lits=zs[d], bound=k, top_id=top, encoding=EncType.seqcounter)
            top = max(top, e.nv)
            cl.extend(e.clauses)
    with Solver(name="g4", bootstrap_with=cl) as s:
        return not s.solve()


def core(A, B, low=True):
    a, b = len(A), len(B)
    R = [tuple(A), tuple(B)]
    if not blocked(a, b, *R):
        return None
    for s, d in sorted({(s, d) for s in (0, 1) for d in R[s]}, key=lambda t: (t[1], t[0]), reverse=not low):
        while d in R[s]:
            i = R[s].index(d)
            T = list(R)
            T[s] = R[s][:i] + R[s][i + 1:]
            if not blocked(a, b, *T):
                break
            R = T
    return R


def work(job):
    k, low = job
    A, B = (tuple(map(int, s.split(","))) for s in k.split("|"))
    r = core(A, B, low)
    t = "NOT BLOCKED" if r is None else "|".join(",".join(map(str, c)) or "-" for c in r)
    return f"{len(A) + len(B)};{len(A)};{len(B)};{t};{k}"


if __name__ == "__main__":
    low = len(sys.argv) < 3 or sys.argv[2] == "low"
    keys = [l.strip().split(";")[-1] for l in sys.stdin]
    with mp.Pool(int(sys.argv[1])) as pool:
        for out in pool.imap(work, [(k, low) for k in keys]):
            print(out, flush=True)
