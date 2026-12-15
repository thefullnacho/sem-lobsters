"""Classify a short historic residual list, using the existing checked SAT encoding."""

import multiprocessing as mp
import sys

from alpha_sat import solve

if __name__ == "__main__":
    with mp.Pool(int(sys.argv[1])) as pool:
        for result in pool.imap(solve, sys.stdin, chunksize=4):
            print(result, flush=True)
