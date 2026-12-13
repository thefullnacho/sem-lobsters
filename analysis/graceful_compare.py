"""Run in the certificate directory after checking both search orders."""

import csv
import sys
from pathlib import Path

import numpy as np

record = np.dtype(
    [
        ("key", "<u8"),
        ("nodes", "<u8"),
        ("cpu_ns", "<u8"),
        ("first", "<u4"),
        ("attempts", "<u4"),
        ("labels", "u1", 25),
        ("root", "u1"),
        ("stage", "u1"),
        ("pad", "u1", 5),
    ]
)


def edges(key):
    stack = []
    n = 0
    for c in bin(int(key))[2:]:
        if c == "1":
            if stack:
                yield stack[-1], n
            stack.append(n)
            n += 1
        else:
            stack.pop()
    if stack or n != 25:
        raise ValueError("bad key")


def summary(path):
    l, b, o, s, n, w, f, r = np.loadtxt(
        path, skiprows=1, delimiter=",", dtype=np.int64
    ).T
    if (n.sum(), n @ o, n @ s, n @ (o * s)) != (104636890, 994526, 295606, 2769):
        raise ValueError("archive margins")
    print(
        path,
        "total,first,reroot,random,calls",
        n.sum(),
        f.sum(),
        n.sum() - f.sum() - r.sum(),
        r.sum(),
        w.sum(),
    )
    for i in [1, 2, 3]:
        h = b >= i
        print("nodes >=", 10 ** (i + 2), "trees", n @ h)
        for label, y in [("odd", o), ("sem", s), ("both", o * s)]:
            expectation = 0
            for k in np.unique(l):
                group = n * (l == k)
                expectation += (group @ h) * (group @ y) / group.sum()
            print(
                label,
                "actual",
                n @ (h * y),
                "expected",
                round((n @ h) * (n @ y) / n.sum(), 3),
                "within leaves",
                round(expectation, 3),
            )


def main():
    a, b = (
        np.memmap(x + ".bin", mode="r", dtype=record) for x in ("graceful", "reverse")
    )
    old = np.memmap(sys.argv[1], mode="r", dtype="<u8").reshape(-1, 3)
    if len(a) != len(b) or len(a) != len(old) or len(a) != 104636890:
        raise ValueError("length")
    for path in ("cross.csv", "reverse.csv"):
        summary(path)
    overlap = 0
    with (
        Path("three-way.csv").open("w") as out,
        Path("outliers.csv").open("w") as extra,
    ):
        one = csv.writer(out, lineterminator="\n")
        two = csv.writer(extra, lineterminator="\n")
        for writer in (one, two):
            writer.writerow(
                [
                    "row",
                    "key",
                    "leaves",
                    "graceful_nodes",
                    "reverse_nodes",
                    "odd_nodes",
                    "sem_stage",
                    "sem_counter",
                    "attempts",
                    "root",
                    "edges",
                    "graceful_labels",
                ]
            )
        for start in range(0, len(a), 500000):
            sl = slice(start, start + 500000)
            x, y = a[sl], b[sl]
            key, odd, sem = old[sl].T
            if not np.array_equal(key, x["key"]) or not np.array_equal(key, y["key"]):
                raise ValueError("key mismatch")
            stage = sem >> 56
            late = (stage != 1) & (stage != 2)
            hard = x["nodes"] >= 10000
            change = y["nodes"] >= 10000
            overlap += int((hard & change).sum())
            both = late & (odd >= 100000)
            tri = both & (hard | change)
            rare = x["nodes"] >= 100000
            for j in np.flatnonzero(tri | rare):
                e = list(edges(key[j]))
                f = x[j]["labels"].astype(int)
                if sorted(f) != list(range(25)) or sorted(
                    abs(f[u] - f[v]) for u, v in e
                ) != list(range(1, 25)):
                    raise ValueError("certificate")
                for writer, mask in ((one, tri), (two, rare)):
                    if mask[j]:
                        writer.writerow(
                            [
                                start + j,
                                key[j],
                                25 - len({u for u, v in e}),
                                x[j]["nodes"],
                                y[j]["nodes"],
                                odd[j],
                                "retry"
                                if not stage[j]
                                else "s" + str(int(stage[j]) - 1),
                                int(sem[j]) % 2**56,
                                x[j]["attempts"],
                                x[j]["root"],
                                " ".join(f"{u}-{v}" for u, v in e),
                                " ".join(map(str, f)),
                            ]
                        )
    print("10k both orders", overlap)
    with open("three-way.csv") as cases:
        rows = list(csv.DictReader(cases))
    print(
        "three-way union",
        len(rows),
        "stable",
        sum(
            min(int(t["graceful_nodes"]), int(t["reverse_nodes"])) >= 10000
            for t in rows
        ),
    )


if __name__ == "__main__":
    main()
