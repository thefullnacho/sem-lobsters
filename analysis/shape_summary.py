"""Run in the shapes output directory. Check totals and compute overlap baselines."""

import numpy as np

for name, expected in [("census.csv", 295606), ("deep.csv", 267130)]:
    a = np.loadtxt(name, skiprows=1, delimiter=",", dtype=np.int64)
    n, s, o, x, r = a[:, 3:].sum(0)
    if (n, s, o, r) != (104636890, expected, 994526, 23458):
        raise ValueError("bad archive totals")
    print(name, "total, SEM, odd, both, retry", n, s, o, x, r)
    for k in range(4):
        overlap = 0.0
        for key in np.unique(a[:, :k], axis=0):
            size, sem, odd, *_ = a[(a[:, :k] == key).all(1), 3:].sum(0)
            overlap += float(sem) * odd / size
        print(
            "group by first",
            k,
            f"columns: expected {overlap:.2f}, observed / expected {x / overlap:.3f}",
        )

all_counts = []
for name in ["density.txt", "density2.txt"]:
    d = np.loadtxt(name, dtype=np.int64).reshape(-1, 2, 5)
    if len(d) != 10907 or np.any(d[:, 0, 4] * 3 != d[:, 1, 4] * 2):
        raise ValueError("bad pair")
    if (
        np.any(d[:, :, 0] < d[:, :, 1])
        or np.any(d[:, :, 1] < d[:, :, 2])
        or np.any(d[:, :, 2] > d[:, :, 3])
    ):
        raise ValueError("impossible completion count")
    counts = np.column_stack((d[:, :, :4].sum(0), (d[:, :, 3] * d[:, :, 4]).sum(0)))
    print(
        name,
        "integral, distinct, viable, completions ignoring leaf swaps, named completions",
    )
    print(counts)
    all_counts.append(counts)
s = sum(all_counts)
print("pooled", s, "ratio", s[1] / s[0], "viable fractions", s[:, 2] / s[:, 1])
