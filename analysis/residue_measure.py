"""Measure how hard each tree is for alpha_sat_fast.py, in solver conflicts.

  residue_measure.py SECONDS WORKERS < trees > out

Input lines end in "n;a-b,...". One output line per tree, in input order:
  outcome;reason;conflicts;decisions;propagations;seconds;n;edges
- outcome is SAT, UNSAT or T (time cap).
- reason is how the tree was decided:
    parity, diam4, pendant   alpha_prefilter.py, no search
    sum                      the sum-equation reachability pass, no search
    search                   CaDiCaL on the full alpha_sat_fast encoding
- conflicts, decisions and propagations are CaDiCaL's own counts, 0 when there was no search.
  They do not depend on the machine or its load. Seconds do.

Every SAT labeling is checked, as in alpha_sat.py.
"""
import multiprocessing as mp
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from pysat.solvers import Solver

import alpha_sat
import alpha_sat_fast
from alpha_prefilter import reason as prefilter_reason


def measure(line):
    n, edges = alpha_sat.parse(line)
    tree = ";".join(line.strip().split(";")[-2:])
    t = time.time()
    g = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v)
        g[v].append(u)
    r = prefilter_reason(g)
    if r:
        return f"UNSAT;{r};0;0;0;{time.time() - t:.3f};{tree}"
    cnf, X, rng, E = alpha_sat_fast.encode(n, edges)
    if cnf is None:
        return f"UNSAT;sum;0;0;0;{time.time() - t:.3f};{tree}"
    with Solver(name="cadical153", bootstrap_with=cnf) as s:
        res = s.solve()
        st = s.accum_stats()
        if res:
            model = set(l for l in s.get_model() if l > 0)
            lab = [next(l for l in rng[v] if X(v, l) in model) for v in range(n)]
            if not alpha_sat.check(n, E, lab):
                raise SystemExit(f"bad labeling for {tree}")
        out = "SAT" if res else "UNSAT"
        return (f"{out};search;{st['conflicts']};{st['decisions']};{st['propagations']};"
                f"{time.time() - t:.3f};{tree}")


def _child(line, conn):
    conn.send(measure(line))
    conn.close()


CTX = mp.get_context("forkserver")


def capped(args):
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
            raise SystemExit(f"solver died on {line.strip()}")
        proc.kill()
        proc.join()
        return out
    proc.kill()
    proc.join()
    return f"T;search;-1;-1;-1;{time.time() - t:.3f};{';'.join(line.strip().split(';')[-2:])}"


def main():
    seconds, workers = float(sys.argv[1]), int(sys.argv[2])
    lines = [l for l in sys.stdin if l.strip()]
    with ThreadPoolExecutor(workers) as pool:
        for out in pool.map(capped, [(l, seconds) for l in lines]):
            print(out, flush=True)


if __name__ == "__main__":
    main()
