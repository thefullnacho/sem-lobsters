"""Exact total-sum test on class degree pairs: can distinct labels reach the target at all?

usage: degree_sum.py < N.keys     (reads degree_block.py lines; prints "SUM;n;key" or "PASS;n;key")
In the setup of notes/predictions-degree.md the edge sums 0..m-1 total m(m-1)/2, and that total is
sum deg(v) s(v) with s a bijection of each class onto 0..size-1. attainable() returns, as a bitmask,
every value one class can give. SUM means no pair of values meets the target, so the pair is blocked.
"""
import sys
from collections import Counter


def attainable(degs):
    cnt = sorted(Counter(degs).items())
    ds = [d for d, _ in cnt]
    states = {tuple(c for _, c in cnt): 1}
    for s in range(len(degs)):
        new = {}
        for left, mask in states.items():
            for j, d in enumerate(ds):
                if left[j]:
                    t = left[:j] + (left[j] - 1,) + left[j + 1:]
                    new[t] = new.get(t, 0) | mask << s * d
        states = new
    return states[(0,) * len(ds)]


def sum_blocked(A, B):
    m = len(A) + len(B) - 1
    t = m * (m - 1) // 2
    a, b = attainable(A), attainable(B)
    return not any(a >> x & 1 and b >> (t - x) & 1 for x in range(t + 1))


if __name__ == "__main__":
    for l in sys.stdin:
        _, _, n, k = l.strip().split(";")
        A, B = (tuple(map(int, s.split(","))) for s in k.split("|"))
        print(f"{'SUM' if sum_blocked(A, B) else 'PASS'};{n};{k}", flush=True)
