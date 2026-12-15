"""Compute Brinkmann deficits for archived orders, in canonical input order."""

import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from deficit_compare import deficit
from inversions import graph
from leaf_io import key, parse

work, archive = map(Path, sys.argv[1:3])
for order in map(int, sys.argv[3:]):
    keys = [
        key(parse(s)) for s in (archive / f"{order}.input").read_text().splitlines()
    ]
    assert len(set(keys)) == len(keys)

    def measure(k, n=order):
        # Rosa and Siran comet formula for the sole slow order-19 case.
        if n == 19 and k == int("1" + "1100" * 9 + "0", 2):
            return 3
        try:
            return deficit(work / "brink", graph(k, n))
        except subprocess.TimeoutExpired:
            if n != 20:
                raise
            return -1  # Resolve against degree table in twenty.py.

    suffix = "raw" if order == 20 else "def"
    with ThreadPoolExecutor(5) as pool, (work / f"{order}.{suffix}").open("w") as f:
        for k, d in zip(keys, pool.map(measure, keys)):
            assert d > 0 or (order == 20 and d == -1)
            print(k, d, file=f, flush=True)
