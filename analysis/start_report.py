"""Summarize start_bench CSV output and the first schedule picks.

Usage: python3 start_report.py validation.csv [test.csv ...]
Run in the directory holding train.scan, test.scan and schedule.h.
"""
import collections
import csv
import re
import sys

import numpy as np

FIELDS = ['rows', 'first', 'plan', 'calls', 'attempts', 'cpu_ns']
for path in sys.argv[1:]:
    total = collections.defaultdict(lambda: np.zeros(6, np.int64))
    block = collections.defaultdict(dict)
    for r in csv.DictReader(open(path)):
        m = int(r['mode'])
        total[m] += [int(r[k]) for k in FIELDS]
        block[(r['repeat'], r['block'])][m] = int(r['cpu_ns'])
    base = total[0][5]
    print(path)
    print('mode  initial  planned  calls/tree  cpu_s   vs_mode0  blocks_faster')
    for m in sorted(total):
        rows, first, plan, calls, _, ns = total[m]
        wins = sum(b[m] < b[0] for b in block.values() if m in b and 0 in b)
        print(f'{m:4d} {first/rows:8.4f} {plan/rows:8.4f} {calls/rows:10.1f} '
              f'{ns/1e9:7.3f} {ns/base:9.3f} {wins:6d}/{len(block)}')

# How the cap-256 schedule's first starts behave on the test scan.
dtype = [('features', 'u1', (25, 12)), ('calls', '<i2', (25, 2))]
text = open('schedule.h').read()
rows = [list(map(int, s.split(','))) for s in re.findall(r'\{([\d,]+)\}', text)]
picks = rows[5]
test = np.fromfile('test.scan', dtype=dtype)
calls = test['calls'].reshape(-1, 50).astype(np.int32)
degree = test['features'][:, :, 0]
left = np.ones(len(test), bool)
print('\ncap-256 schedule on test.scan: start, root, order, leaf share, solved here, cumulative')
for k, choice in enumerate(picks[:6]):
    root, order = divmod(choice, 2)
    hit = (calls[:, choice] > 0) & (calls[:, choice] <= 256)
    left &= ~hit
    print(f'{k}: {choice:2d} root {root:2d} order {order} '
          f'leaf {np.mean(degree[:, root] == 1):.3f} '
          f'solved {hit.mean():.4f} cumulative {1 - left.mean():.4f}')
