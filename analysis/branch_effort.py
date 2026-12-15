"""Does alpha search and SAT effort jump with the number of identical branches at one vertex?

For each tree, every vertex v splits the tree into branches (components of T - v, rooted at
v's neighbour). Two features:
  same = largest number of isomorphic branches with at least 2 vertices at one vertex
  legs = largest number of pendant 2-edge paths at one vertex
Leaves are left out of `same` because many leaves on one vertex is a caterpillar trait,
and caterpillars always have alpha-labelings.

Usage: python3 -B analysis/branch_effort.py FEATURES_OUT [label=path ...]
Each path holds tree lines ending in 'n;a-b,...' (alpha_edge text or alpha_sat output).
Writes one TSV row per tree: label, line number, same, legs, and the SAT outcome and
seconds when the line is alpha_sat output.
"""

import sys
from collections import Counter
from multiprocessing import Pool


def parse(line):
    n, edges = line.strip().split(";")[-2:]
    g = [[] for _ in range(int(n))]
    for e in edges.split(","):
        a, b = map(int, e.split("-"))
        g[a].append(b)
        g[b].append(a)
    return g


def features(line):
    g = parse(line)
    memo = {}

    def canon(u, p):
        # Iterative post-order so deep paths do not hit the recursion limit.
        stack = [(u, p, False)]
        while stack:
            x, q, done = stack.pop()
            if (x, q) in memo:
                continue
            kids = [y for y in g[x] if y != q]
            if done:
                memo[(x, q)] = "(" + "".join(sorted(memo[(y, x)] for y in kids)) + ")"
            else:
                stack.append((x, q, True))
                stack.extend((y, x, False) for y in kids if (y, x) not in memo)
        return memo[(u, p)]

    leg = "(())"
    same = legs = 0
    for v in range(len(g)):
        c = Counter(canon(u, v) for u in g[v])
        legs = max(legs, c[leg])
        same = max([same] + [k for s, k in c.items() if s != "()"])
    return same, legs


def row(item):
    label, i, line = item
    same, legs = features(line)
    parts = line.split(";")
    sat = parts[:2] if parts[0] in ("SAT", "UNSAT", "T") else ["", ""]
    return f"{label}\t{i}\t{same}\t{legs}\t{sat[0]}\t{sat[1]}"


def items(specs):
    for spec in specs:
        label, path = spec.split("=", 1)
        with open(path) as f:
            for i, line in enumerate(f):
                yield label, i, line


if __name__ == "__main__":
    out, specs = sys.argv[1], sys.argv[2:]
    with Pool(int(__import__("os").environ.get("PROCS", "2"))) as pool, open(out, "w") as f:
        for r in pool.imap(row, items(specs), chunksize=2000):
            print(r, file=f)
