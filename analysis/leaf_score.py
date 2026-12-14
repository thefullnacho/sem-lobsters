"""Score a complete set of tree shapes using the frozen leaf-move metrics."""

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import numpy as np
from leaf_io import load
from scipy.sparse.csgraph import connected_components


def measure(info, A):
    degree = info[:, 5]
    diam = info[:, 1]
    internal = np.diff(A.indptr)
    _, labels = connected_components(A, directed=False)
    largest = int(np.bincount(labels).max())
    cuts = {}
    for k in range(int(diam.min()), int(diam.max())):
        low = diam <= k
        volume = int(min(internal[low].sum(), internal[~low].sum()))
        if volume:
            cross = int((A @ (~low).astype(np.int32))[low].sum())
            cuts[k] = Fraction(cross, volume)
    minimum = [k for k in cuts if cuts[k] == min(cuts.values())]
    live = np.ones(len(info), dtype=np.int32)
    shells = []
    while live.any():
        nxt = (A @ live == degree).astype(np.int32)
        removed = int(live.sum() - nxt.sum())
        if removed <= 0:
            raise ValueError("No exit from remaining set")
        shells.append(removed)
        live = nxt
    return {
        "trees": len(info),
        "internal": int(A.nnz),
        "moves": int(degree.sum()),
        "largest": largest,
        "conductance": {k: str(v) for k, v in cuts.items()},
        "minimizers": minimum,
        "shells": shells,
    }


def grade(result):
    inside, total = result["internal"], result["moves"]
    return {
        "retention": 48 * total <= 100 * inside <= 52 * total,
        "component": 100 * result["largest"] > 99 * result["trees"],
        "split": result["minimizers"] == [7],
        "escape": len(result["shells"]) in (5, 6),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int)
    parser.add_argument("trees", type=Path)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--grade-leftovers", action="store_true")
    args = parser.parse_args()
    digest = hashlib.sha256()
    total = 0
    with args.trees.open("rb") as lines:
        for line in lines:
            if not line.startswith(f"{args.n};".encode()):
                parser.error("wrong tree order or format")
            digest.update(line)
            total += 1
    if not total:
        parser.error("empty set")
    result = measure(*load(args.n, total, args.trees, args.binary))
    result.update(order=args.n, sha256=digest.hexdigest())
    if args.grade_leftovers:
        if args.n != 27:
            parser.error("leftover predictions are for order 27 only")
        result["hits"] = grade(result)
    print(json.dumps(result, indent=2))
