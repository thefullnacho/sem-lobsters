"""Parity obstruction to alpha-labelings of trees.

Lemma. Let T be a tree with n vertices and m = n - 1 edges, and O its set of odd-degree
vertices. If O is exactly one colour class C, with a = |C|, and neither
0 + 1 + ... + (a - 1) nor (n - a) + ... + (n - 1) has the parity of m(m + 1)/2,
then T has no alpha-labeling.

Proof. In an alpha-labeling the low class gets exactly the labels 0..|L|-1 and the high
class the rest. The edge differences are 1..m, so their sum is m(m + 1)/2. Mod 2,
|f(u) - f(v)| = f(u) + f(v), so that sum is congruent to sum_v deg(v) f(v), which is
congruent to the sum of f over O = C. C is either the low class (labels 0..a-1) or
the high class (labels n-a..n-1), and both parities are wrong.

Usage: python3 -B analysis/parity_block.py < trees   (lines ending 'n;a-b,...')
Prints each blocked line; summary on stderr.
"""

import sys

from branch_effort import parse


def blocked(g):
    n, m = len(g), len(g) - 1
    side = [-1] * n
    side[0], queue = 0, [0]
    for x in queue:
        for y in g[x]:
            if side[y] < 0:
                side[y] = 1 - side[x]
                queue.append(y)
    odd = {v for v in range(n) if len(g[v]) % 2}
    target = m * (m + 1) // 2 % 2
    for s in (0, 1):
        cls = {v for v in range(n) if side[v] == s}
        if cls == odd:
            a = len(cls)
            return a * (a - 1) // 2 % 2 != target and sum(range(n - a, n)) % 2 != target
    return False


if __name__ == "__main__":
    total = hits = 0
    for line in sys.stdin:
        total += 1
        if blocked(parse(line)):
            hits += 1
            sys.stdout.write(line)
    print(f"{total} trees, {hits} parity-blocked", file=sys.stderr)
