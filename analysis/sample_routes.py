"""Read the complete order-25 SEM stream on stdin, save two disjoint random samples."""

import random
import sys

count = 104_636_890
N = 100_000
positions = random.Random(20261213).sample(range(count), 2 * N)
targets = sorted((pos, j) for j, pos in enumerate(positions))
rows = [None] * (2 * N)
k = 0
for i, line in enumerate(sys.stdin.buffer):
    if k < len(targets) and targets[k][0] == i:
        _, j = targets[k]
        n, edges, *_ = line.split(b";")
        if n != b"25" or edges.count(b",") != 23:
            raise ValueError(i)
        rows[j] = n + b";" + edges + b"\n"
        k += 1
if i + 1 != count or len(set(rows)) != 2 * N or k != 2 * N:
    raise ValueError((i + 1, k))
for name, part in [("train", rows[:N]), ("test", rows[N:])]:
    with open(name + ".trees", "xb") as f:
        f.writelines(part)
