"""Decide alpha-labeling existence for trees with a SAT solver (python-sat, CaDiCaL).

Encoding. Complementing an alpha-labeling (f -> m - f) swaps the colour classes,
so the class of vertex 0 can be the lower one: it takes labels 0..lam with
lam = |class| - 1, the other class takes lam+1..m. x[v,l] is "v has label l",
exactly one per vertex and one per label. y[e,d] is "edge e has value d", tied
to x in both directions, and each value 1..m is on exactly one edge. Isomorphic
sibling subtrees are interchangeable, so their roots' labels are ordered.

usage: alpha_sat.py SECONDS WORKERS < trees > out
input lines end in "N;u-v,u-v,..." (any leading ';' fields are kept)
output lines (in input order): SAT|UNSAT|T;seconds;labels or -;original line
Every SAT labeling is checked before it is printed.
"""
import multiprocessing as mp
import sys
from concurrent.futures import ThreadPoolExecutor
import time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver


def parse(line):
    parts = line.strip().split(';')
    n = int(parts[-2])
    edges = [tuple(map(int, e.split('-'))) for e in parts[-1].split(',')]
    return n, edges


def colour(n, adj):
    side = [-1] * n
    side[0] = 0
    stack = [0]
    while stack:
        v = stack.pop()
        for w in adj[v]:
            if side[w] < 0:
                side[w] = 1 - side[v]
                stack.append(w)
    return side


def sibling_classes(n, adj):
    """Groups of siblings (rooted at vertex 0) with isomorphic subtrees."""
    parent = [-1] * n
    order = [0]
    parent[0] = 0
    for v in order:
        for w in adj[v]:
            if parent[w] < 0:
                parent[w] = v
                order.append(w)
    code = [''] * n
    for v in reversed(order):
        code[v] = '(' + ''.join(sorted(code[w] for w in adj[v] if parent[w] == v and w != 0)) + ')'
    groups = []
    for v in order:
        kids = [w for w in adj[v] if parent[w] == v and w != 0]
        byc = {}
        for w in kids:
            byc.setdefault(code[w], []).append(w)
        groups += [g for g in byc.values() if len(g) > 1]
    return groups


def encode(n, edges):
    m = n - 1
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    side = colour(n, adj)
    lower = [v for v in range(n) if side[v] == 0]
    lam = len(lower) - 1
    rng = [range(0, lam + 1) if side[v] == 0 else range(lam + 1, m + 1) for v in range(n)]
    pool = IDPool()
    X = lambda v, l: pool.id(('x', v, l))
    Y = lambda e, d: pool.id(('y', e, d))
    cnf = []

    def exactly_one(lits):
        cnf.extend(CardEnc.equals(lits=lits, bound=1, vpool=pool, encoding=EncType.seqcounter).clauses)

    for v in range(n):
        exactly_one([X(v, l) for l in rng[v]])
    for l in range(m + 1):
        cls = 0 if l <= lam else 1
        exactly_one([X(v, l) for v in range(n) if side[v] == cls])
    E = [(u, w) if side[u] == 0 else (w, u) for u, w in edges]
    for e, (u, w) in enumerate(E):
        exactly_one([Y(e, d) for d in range(1, m + 1)])
        for lu in rng[u]:
            for lw in rng[w]:
                cnf.append([-X(u, lu), -X(w, lw), Y(e, lw - lu)])
            for d in range(1, m + 1):
                if lu + d in rng[w]:
                    cnf.append([-Y(e, d), -X(u, lu), X(w, lu + d)])
                else:
                    cnf.append([-Y(e, d), -X(u, lu)])
    for d in range(1, m + 1):
        exactly_one([Y(e, d) for e in range(m)])
    for g in sibling_classes(n, adj):
        for a, b in zip(g, g[1:]):
            for la in rng[a]:
                for lb in rng[b]:
                    if lb <= la:
                        cnf.append([-X(a, la), -X(b, lb)])
    return cnf, X, rng, E


def check(n, E, lab):
    m = n - 1
    if sorted(lab) != list(range(m + 1)):
        return False
    lows = [lab[u] for u, _ in E]
    highs = [lab[w] for _, w in E]
    lam = max(lows)
    if min(highs) <= lam:
        return False
    return sorted(abs(lab[u] - lab[w]) for u, w in E) == list(range(1, m + 1))


def solve(line):
    n, edges = parse(line)
    t = time.time()
    cnf, X, rng, E = encode(n, edges)
    with Solver(name='cadical153', bootstrap_with=cnf) as s:
        res = s.solve()
        dt = time.time() - t
        if not res:
            return f'UNSAT;{dt:.2f};-;{line.strip()}'
        model = set(l for l in s.get_model() if l > 0)
        lab = [next(l for l in rng[v] if X(v, l) in model) for v in range(n)]
        if not check(n, E, lab):
            raise SystemExit(f'bad labeling for {line.strip()}')
        return f'SAT;{dt:.2f};{" ".join(map(str, lab))};{line.strip()}'


def _child(line, conn):
    conn.send(solve(line))
    conn.close()


# forkserver, not fork: forking from worker threads can copy a held lock
# into the child, which then hangs at exit (seen on the order-25 run).
CTX = mp.get_context('forkserver')


def capped(args):
    """Solve in a child process and kill it at the cap (CaDiCaL ignores interrupt)."""
    line, seconds = args
    t = time.time()
    recv, send = CTX.Pipe(duplex=False)
    proc = CTX.Process(target=_child, args=(line, send))
    proc.start()
    send.close()
    if recv.poll(seconds):
        try:
            out = recv.recv()
        except EOFError:
            raise SystemExit(f'solver died on {line.strip()}')
        # The result is in hand; never wait on the child's own exit.
        proc.kill()
        proc.join()
        return out
    proc.kill()
    proc.join()
    return f'T;{time.time() - t:.2f};-;{line.strip()}'


def main():
    seconds, workers = float(sys.argv[1]), int(sys.argv[2])
    lines = [l for l in sys.stdin if l.strip()]
    with ThreadPoolExecutor(workers) as pool:
        for out in pool.map(capped, [(l, seconds) for l in lines]):
            print(out, flush=True)


if __name__ == '__main__':
    main()
