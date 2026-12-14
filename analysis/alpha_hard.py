"""Are trees hard for all three searches more often non-alpha than matched controls?

Hypothesis fixed before running (2026-12-13): the 104 order-25 trees in three-way.csv
(hard for graceful, odd-graceful and SEM search) have positive alpha-deficit more often
than random trees with the same leaf count and diameter. One-sided Fisher exact test.

Usage: python3 alpha_hard.py MATCHED_BIN THREE_WAY_CSV ALPHADEFICIT_BINARY > alpha_hard.csv
Controls: 5 per case, drawn with seed 20261214 from 3,000,000 random inventory rows,
excluding every case row.
"""
import collections
import csv
import random
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from to_multicode import multicode  # noqa: E402

N = 25
PER_CASE = 5


def decode(key):
    """50-bit key, read from bit 49 down: 1 opens a vertex, 0 closes it."""
    stack, edges, n = [], [], 0
    for i in range(49, -1, -1):
        if key >> i & 1:
            if stack:
                edges.append((stack[-1], n))
            stack.append(n)
            n += 1
        else:
            stack.pop()
    assert n == N and not stack
    return edges


def shape(edges):
    adj = [[] for _ in range(N)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)

    def far(s):
        dist = [-1] * N
        dist[s] = 0
        queue = [s]
        for x in queue:
            for y in adj[x]:
                if dist[y] < 0:
                    dist[y] = dist[x] + 1
                    queue.append(y)
        end = max(range(N), key=dist.__getitem__)
        return end, dist[end]

    leaves = sum(len(a) == 1 for a in adj)
    return leaves, far(far(0)[0])[1]


def deficit(binary, edges):
    out = subprocess.run([binary], input=multicode(N, edges), capture_output=True,
                         timeout=600, check=True).stderr
    found = re.findall(rb'alpha-deficit (\d+): 1', out)
    if len(found) != 1:
        raise RuntimeError(out)
    return int(found[0])


def fisher_greater(a, b, c, d):
    """P(X >= a) for the 2x2 table [[a, b], [c, d]] with fixed margins."""
    from math import comb
    row, col, total = a + b, a + c, a + b + c + d
    top = min(row, col)
    denom = comb(total, col)
    return sum(comb(row, k) * comb(total - row, col - k) for k in range(a, top + 1)) / denom


def main():
    matched, cases_csv, binary = sys.argv[1:4]
    keys = np.memmap(matched, mode='r', dtype='<u8').reshape(-1, 3)[:, 0]
    cases = list(csv.DictReader(open(cases_csv)))
    excluded = {int(r['row']) for r in cases}
    need = collections.Counter()
    case_shape = {}
    for r in cases:
        e = decode(int(r['key']))
        case_shape[int(r['row'])] = shape(e)
        need[shape(e)] += PER_CASE

    rng = random.Random(20261214)
    pool = collections.defaultdict(list)
    for row in sorted(rng.sample(range(len(keys)), 3_000_000)):
        if row in excluded:
            continue
        key = int(keys[row])
        s = shape(decode(key))
        if len(pool[s]) < need[s]:
            pool[s].append((row, key))
    short = {s: need[s] - len(pool[s]) for s in need if len(pool[s]) < need[s]}
    if short:
        print('# controls short for (leaves, diameter):', short, file=sys.stderr)

    w = csv.writer(sys.stdout)
    w.writerow(['group', 'row', 'key', 'leaves', 'diameter', 'alpha_deficit'])
    tally = collections.Counter()
    for r in cases:
        e = decode(int(r['key']))
        d = deficit(binary, e)
        tally['case', d > 0] += 1
        w.writerow(['case', r['row'], r['key'], *case_shape[int(r['row'])], d])
    for s in sorted(pool):
        for row, key in pool[s]:
            d = deficit(binary, decode(key))
            tally['control', d > 0] += 1
            w.writerow(['control', row, key, *s, d])

    a, b = tally['case', True], tally['case', False]
    c, d = tally['control', True], tally['control', False]
    print(f'# cases non-alpha {a}/{a + b}, controls non-alpha {c}/{c + d}, '
          f'one-sided Fisher p = {fisher_greater(a, b, c, d):.3g}', file=sys.stderr)


if __name__ == '__main__':
    main()
