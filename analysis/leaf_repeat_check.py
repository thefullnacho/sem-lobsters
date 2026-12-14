"""Check the order-26 repeated-branch observation using the order-25 baseline."""

import sys
from collections import Counter
from pathlib import Path

import numpy as np
from leaf_io import key, load, parse
from leaf_score import measure


def most(g):
    # Root each component at the neighbor of the removed vertex.
    def code(v, p):
        return "(" + "".join(sorted(code(u, v) for u in g[v] if u != p)) + ")"

    return max(
        (
            (multiplicity, shape)
            for v, ns in enumerate(g)
            for shape, multiplicity in Counter(
                code(u, v) for u in ns if len(g[u]) > 1
            ).items()
        ),
        default=(0, ""),
    )


def distances(a, degree):
    live = np.ones(len(degree), dtype=int)
    depth = np.zeros(len(degree), dtype=int)
    while live.any():
        depth += live
        nxt = (a @ live == degree).astype(int)
        assert nxt.sum() < live.sum()
        live = nxt
    return depth


def run(n, archive, binary):
    info, A = load(n, {25: 52174, 26: 93030}[n], archive / "left.txt", binary)
    records = {}
    with (archive / ("left.sat" if n == 25 else "left4.sat")).open() as f:
        for line in f:
            status = line.split(";", 1)[0]
            if status == "SAT":
                continue
            assert status == "UNSAT" or (status == "T" and n == 25)
            g = parse(line)
            k = key(g)
            assert k not in records
            records[k] = (status, *most(g))
    if n == 25:
        with (archive / "non25.txt").open() as f:
            assert {key(parse(line)) for line in f} == set(records)
    neg = np.isin(info[:, 0], list(records))
    assert neg.sum() == len(records) == {25: 36903, 26: 58241}[n]
    info = info[neg]
    A = A[neg][:, neg]
    keys = info[:, 0]
    inferred = np.array([records[k][0] == "T" for k in keys])
    assert inferred.sum() == (39 if n == 25 else 0)
    copies = np.array([records[k][1] for k in keys])
    depth = distances(A, info[:, 5])
    assert (
        np.bincount(depth)[1:].tolist()
        == {25: [34939, 1801, 146, 15, 2], 26: [55142, 2842, 232, 21, 4]}[n]
    )
    deep = depth >= 4
    print(
        "order",
        n,
        "deep",
        deep.sum(),
        "repeated",
        sum(copies >= 7),
        "both",
        sum(deep & (copies >= 7)),
    )
    print(
        "multiplicity and rooted shape",
        sorted(Counter(records[k][1:] for k in keys[deep]).items()),
    )
    for k in keys[deep & (copies < 7)]:
        print("exception", k, records[k])
    rest = copies < 7
    score = measure(info[rest], A[rest][:, rest])
    print(
        "retained",
        score["trees"],
        "internal",
        score["internal"],
        "moves",
        score["moves"],
        "largest",
        score["largest"],
        "cut",
        score["minimizers"],
        "exit shells",
        score["shells"],
        "max distance to alpha",
        depth[rest].max(),
    )
    if n == 25:
        print("timeout depths", np.bincount(depth[inferred]).tolist())
        # Worst case for depth if every timeout is an exit.
        known = ~inferred
        lower = distances(A[known][:, known], info[known, 5])
        print(
            "excluding timeouts",
            np.bincount(lower)[1:].tolist(),
            "deep keys identical",
            np.array_equal(keys[known][lower >= 4], keys[deep]),
        )


for order in (25, 26):
    run(order, Path(sys.argv[1]) / f"full{order}", Path(sys.argv[2]) / f"{order}.bin")
