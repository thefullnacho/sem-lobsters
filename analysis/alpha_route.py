"""One alpha search, three labelings: graceful, odd-graceful and super edge-magic.

ALPHA_PRINT is multi_alphadeficit with one added line after alpha_deficit() in main that
prints "deficit;label_1,...,label_n" to stdout (labels 1..n, zero when deficit > 0).
That patched copy is kept outside the repository: the released program is unmodified.

From an alpha-labeling f (0..m) whose lower class holds 0..lam:
  graceful      f itself
  odd-graceful  lower 2f, upper 2f-1         differences 2(b-a)-1 = 1,3,...,2m-1
  SEM           lower lam-f+1, upper f+1     sums lam+2+(b-a): m consecutive integers
Each derived labeling is checked from scratch. Wall time per tree includes process start.

Usage: python3 alpha_route.py ALPHA_PRINT < alpha_hard.csv > alpha_route.csv
"""
import csv
import subprocess
import sys
import time

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from alpha_hard import decode  # noqa: E402
from to_multicode import multicode  # noqa: E402

N, M = 25, 24


def check(edges, f, kind):
    if len(set(f)) != N:
        return False
    diffs = sorted(abs(f[u] - f[v]) for u, v in edges)
    if kind == 'graceful':
        return 0 <= min(f) and max(f) <= M and diffs == list(range(1, M + 1))
    if kind == 'odd':
        return 0 <= min(f) and max(f) <= 2 * M - 1 and diffs == list(range(1, 2 * M, 2))
    sums = sorted(f[u] + f[v] for u, v in edges)
    return sorted(f) == list(range(1, N + 1)) and sums == list(range(sums[0], sums[0] + M))


def derive(edges, f):
    adj = [[] for _ in range(N)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    low = [None] * N
    root = f.index(0)
    low[root] = True
    stack = [root]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if low[v] is None:
                low[v] = not low[u]
                stack.append(v)
    lam = max(f[v] for v in range(N) if low[v])
    if any(f[v] <= lam for v in range(N) if not low[v]):
        return None
    odd = [2 * f[v] if low[v] else 2 * f[v] - 1 for v in range(N)]
    sem = [lam - f[v] + 1 if low[v] else f[v] + 1 for v in range(N)]
    return check(edges, f, 'graceful'), check(edges, odd, 'odd'), check(edges, sem, 'sem')


def main():
    binary = sys.argv[1]
    out = csv.writer(sys.stdout)
    out.writerow(['group', 'row', 'alpha_deficit', 'seconds', 'graceful_ok', 'odd_ok', 'sem_ok'])
    for r in csv.DictReader(sys.stdin):
        edges = decode(int(r['key']))
        start = time.perf_counter()
        line = subprocess.run([binary], input=multicode(N, edges), capture_output=True,
                              check=True).stdout.decode().strip()
        seconds = time.perf_counter() - start
        deficit, labels = line.split(';')
        if deficit != r['alpha_deficit']:
            raise RuntimeError(f'deficit changed for row {r["row"]}')
        ok = ('', '', '')
        if deficit == '0':
            ok = derive(edges, [int(x) - 1 for x in labels.split(',')]) or ('bad', 'bad', 'bad')
        out.writerow([r['group'], r['row'], deficit, f'{seconds:.6f}', *ok])


if __name__ == '__main__':
    main()
