"""Certify BLOCKED degree pairs: solve again with proof logging and check each proof independently.

usage: degree_prove.py RUP_CHECK WORKERS < lines ending in ";A|B" > out
The formula is the one degree_settle.decide builds (captured, not rewritten). Output per pair:
  result;proof steps;seconds;key    result is PROOF (checked by rup_check.cpp), SUM (the total-sum
  equation has no solution; exact arithmetic, confirmed by a second implementation here), or FAIL.
The proof covers the formula. That the formula states the degree conditions is checked elsewhere
(degree_block_check.py, and agreement between the two encodings).
"""
import multiprocessing as mp
import os
import subprocess
import sys
import tempfile
import time

from pysat.solvers import Solver

import degree_settle


class Captured(Exception):
    pass


def grab(name, bootstrap_with):
    raise Captured(bootstrap_with)


def totals(degs):
    """All values of sum deg*position, by choosing the degree at each position; plain sets."""
    states = {tuple(sorted(degs)): {0}}
    for i in range(len(degs)):
        new = {}
        for left, vals in states.items():
            for d in set(left):
                j = left.index(d)
                new.setdefault(left[:j] + left[j + 1:], set()).update(v + d * i for v in vals)
        states = new
    return states[()]


def formula(A, B, hub=None):
    degree_settle.Solver = grab
    try:
        r = degree_settle.decide(A, B, 0, hub=hub)
    except Captured as c:
        return c.args[0]
    assert r == "BLOCKED"
    return None


def prove(cl, checker):
    with Solver(name="g4", bootstrap_with=cl, with_proof=True) as s:
        if s.solve():
            return "FAIL", 0
        proof = s.get_proof()
    with tempfile.TemporaryDirectory() as d:
        with open(d + "/f.cnf", "w") as f:
            f.write(f"p cnf {max(abs(l) for c in cl for l in c)} {len(cl)}\n")
            f.writelines(" ".join(map(str, c)) + " 0\n" for c in cl)
        with open(d + "/p", "w") as f:
            f.write("\n".join(proof) + "\n")
        out = subprocess.run([checker, d + "/f.cnf", d + "/p"], capture_output=True, text=True).stdout.split()
    return ("PROOF", int(out[1])) if out and out[0] == "VERIFIED" else ("FAIL", 0)


def work(job):
    k, checker = job
    t = time.time()
    A, B = (tuple(map(int, s.split(","))) for s in k.split("|"))
    cl = formula(A, B)
    if cl is None:
        m = len(A) + len(B) - 1
        b = totals(B)
        r, steps = ("FAIL" if any(m * (m - 1) // 2 - x in b for x in totals(A)) else "SUM"), 0
    else:
        r, steps = prove(cl, checker)
    return f"{r};{steps};{time.time() - t:.2f};{k}"


if __name__ == "__main__":
    checker, workers = os.path.abspath(sys.argv[1]), int(sys.argv[2])
    keys = [l.strip().split(";")[-1] for l in sys.stdin]
    with mp.Pool(workers) as pool:
        for out in pool.imap_unordered(work, [(k, checker) for k in keys]):
            print(out, flush=True)
