"""Read saved leaf maps, preserving their distinction between negatives and solver misses."""

import sys
from pathlib import Path

import numpy as np
from leaf_io import load

history, alpha, out = map(Path, sys.argv[1:])
for n in [25, 26, 27]:
    folder = alpha / f"full{n}"
    if n in (25, 26):
        info, A = load(
            n,
            36903 if n == 25 else 58241,
            history / f"{n}.input",
            history / f"{n}.moves",
        )
    else:
        info, A = load(n, 169832, folder / "S_stage2.txt", folder / "map27.bin")
    live = np.ones(len(info), dtype=int)
    depth = np.zeros_like(live)
    while live.any():
        depth += live
        nxt = (A @ live == info[:, 5]).astype(int)
        assert nxt.sum() < live.sum()
        live = nxt
    np.column_stack((info, depth)).astype("<i8").tofile(out / f"{n}.meta")
    info[:, 0].tofile(out / f"{n}.keys")
    print(
        n,
        "negatives" if n < 27 else "leftovers",
        np.bincount(depth),
        info[depth == depth.max()],
        flush=True,
    )
    if n != 27:
        info, A = load(
            n,
            52174 if n == 25 else 93030,
            folder / "left.txt",
            history.parent / "geometry" / f"{n}.bin",
        )
    arms = info[:, 4]
    print(
        "stage two misses",
        n,
        len(info),
        "at least 8 legs",
        sum(arms >= 8),
        "mean",
        arms.mean(),
        "max",
        arms.max(),
        flush=True,
    )
