"""Compare exact gracious inversions and alpha-deficit, keyed by center code."""

import csv
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from inversions import graph, score
from leaf_io import key, parse
from to_multicode import multicode


def deficit(binary, g):
    edges = [(v, w) for v, a in enumerate(g) for w in a if v < w]
    run = subprocess.run(
        [binary],
        input=multicode(len(g), edges),
        capture_output=True,
        check=True,
        timeout=30,
    )
    (d,) = re.findall(rb"alpha-deficit (\d+): 1\b", run.stderr)
    return int(d)


def audit(root, work, end):
    expected = []
    totals = [1, 2, 5, 11, 22, 44, 82, 147, 254, 432]
    for n in range(7, end + 1):
        if root is None:
            with Path("notes/inversions/paired.csv").open() as source:
                batch = [
                    int(r["key"]) for r in csv.DictReader(source) if int(r["n"]) == n
                ]
        else:
            batch = [
                key(parse(s)) for s in (root / f"{n}.input").read_text().splitlines()
            ]
        assert len(set(batch)) == len(batch) == totals[n - 7]
        expected.extend(batch)
    assert all(k.bit_length() % 2 == 0 for k in expected)
    if not (work / "out").exists():
        with (work / "out").open("w") as out:
            subprocess.run(
                [work / "exact"],
                input="".join(f"{k}\n" for k in expected),
                text=True,
                stdout=out,
                check=True,
            )
    with (work / "out").open() as f, (work / "paired.csv").open("w") as dest:
        w = csv.writer(dest, lineterminator="\n")
        w.writerow(["n", "key", "deficit", "minimum", "labels"])
        for k in expected:
            got, i, *labels = map(int, next(f).split())
            n = k.bit_length() // 2
            g = graph(k, n)
            assert k == got and score(g, k, labels) == i
            d = deficit(work / "brink", g)
            assert d > 0
            w.writerow([n, k, d, i, " ".join(map(str, labels))])

        assert not f.read()
    with (work / "paired.csv").open() as f:
        rows = [
            (int(r["n"]), int(r["deficit"]), int(r["minimum"]))
            for r in csv.DictReader(f)
        ]
    print(sorted(Counter((d, i) for n, d, i in rows).items()))
    for n in sorted({r[0] for r in rows}):
        by_d = Counter((d, i) for order, d, i in rows if order == n)
        print(n, sorted(by_d.items()))
    print(
        "Within order, larger deficit vs smaller",
        Counter(
            (i > j) - (i < j)
            for n, d, i in rows
            for m, e, j in rows
            if n == m and d > e
        ),
    )


if __name__ == "__main__":
    audit(
        Path(sys.argv[1]) if sys.argv[1] != "-" else None,
        Path(sys.argv[2]),
        int(sys.argv[3]),
    )
