"""Exact alpha-deficit of the length-2 spider family.

S(k, l, t): a hub with k pendant 2-paths (hub - middle - end), l pendant leaves
and one pendant path of length t. Runs Brinkmann's multi_alphadeficit (patched
to print, as in alpha_route.py) on each tree with a time cap.

usage: python3 spider_family.py MA_PRINT KMAX LMAX TMAX NMAX CAP_SECONDS
prints k,l,t,n,deficit,seconds  (deficit T = cap reached)
"""
import subprocess
import sys
import time

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from to_multicode import multicode


def spider(k, l, t):
    edges, n = [], 1
    for _ in range(k):
        edges += [(0, n), (n, n + 1)]
        n += 2
    for _ in range(l):
        edges.append((0, n))
        n += 1
    prev = 0
    for _ in range(t):
        edges.append((prev, n))
        prev = n
        n += 1
    return n, edges


def deficit(binary, n, edges, cap):
    start = time.time()
    try:
        out = subprocess.run([binary], input=multicode(n, edges), capture_output=True,
                             timeout=cap).stdout.decode().split(';')[0]
    except subprocess.TimeoutExpired:
        out = 'T'
    return out, time.time() - start


def main():
    binary = sys.argv[1]
    kmax, lmax, tmax, nmax = map(int, sys.argv[2:6])
    cap = float(sys.argv[6])
    print('k,l,t,n,deficit,seconds')
    for k in range(2, kmax + 1):
        for l in range(lmax + 1):
            for t in range(tmax + 1):
                n, edges = spider(k, l, t)
                if n > nmax:
                    break
                d, s = deficit(binary, n, edges, cap)
                print(f'{k},{l},{t},{n},{d},{s:.2f}', flush=True)


if __name__ == '__main__':
    main()
