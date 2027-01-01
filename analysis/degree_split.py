"""Decide one degree pair by cases on the position of the unique largest degree in the first class.

usage: degree_split.py SECONDS KEY
The mirror s -> size-1-s maps position i to size-1-i, so positions 0..ceil(size/2)-1 cover everything.
BLOCKED needs every case BLOCKED.
"""
import multiprocessing as mp
import sys
import time

from degree_settle import decide


def case(j):
    A, B, sec, i = j
    t = time.time()
    return i, decide(A, B, sec, hub=i), round(time.time() - t, 1)


if __name__ == "__main__":
    A, B = (tuple(map(int, s.split(","))) for s in sys.argv[2].split("|"))
    jobs = [(A, B, float(sys.argv[1]), i) for i in range((len(A) + 1) // 2)]
    with mp.Pool(len(jobs)) as pool:
        out = []
        for r in pool.imap_unordered(case, jobs):
            out.append(r)
            print("case", *r, file=sys.stderr, flush=True)
    rs = {r for _, r, _ in out}
    ans = "OPEN" if "OPEN" in rs else "T" if "T" in rs else "BLOCKED"
    print(f"{ans};{max(t for *_, t in out)};{len(A) + len(B)};{sys.argv[2]}")
