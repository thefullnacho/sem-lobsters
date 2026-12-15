"""Check the lower bound against explicit gracious witnesses on pure spiders."""

import csv
import os
import struct
import subprocess
import sys

from gracious_check import verify

writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["legs", "hub", "inversions", "labels_hub_then_middle_tip_pairs"])
for k in range(3, 14):
    n = 2 * k + 1
    key = int("1" + "1100" * k + "0", 2)
    for budget in (512, 17):
        result = subprocess.check_output(
            [sys.argv[1], str(n), "2048", str(budget)],
            input=struct.pack("<Q", key),
            env={**os.environ, "OMP_NUM_THREADS": "1"},
            stderr=subprocess.DEVNULL,
        )
        code, calls, row = result.decode().strip().split(";")
        assert int(code) == key
        if row == "-":
            continue
        labels = list(map(int, row.split()))
        if labels[0] > labels[1]:
            labels = [2 * k - x for x in labels]
        verify(key, n, labels)
        inv = sum(a > b for a in labels[::2] for b in labels[1::2])
        assert labels[0] in [0, 1] and 6 * inv == (k - 1) * (k - 2 * labels[0])
        possible = [
            (k - 1) * (k - 2 * h) // 6 for h in (0, 1) if (k - 1) * (k - 2 * h) % 6 == 0
        ]
        if inv == min(possible):
            writer.writerow([k, labels[0], inv, " ".join(map(str, labels))])
            break
    else:
        raise RuntimeError(f"no minimum witness for k={k}")
