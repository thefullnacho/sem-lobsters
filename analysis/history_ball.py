"""Generate the complete local neighborhood from scratch by direct leaf moves."""

import sys

from leaf_io import brute, key


def graph(code):
    adj = []
    stack = []
    for bit in bin(code)[2:]:
        if bit == "1":
            v = len(adj)
            adj.append(set())
            if stack:
                adj[stack[-1]].add(v)
                adj[v].add(stack[-1])
            stack.append(v)
        else:
            stack.pop()
    return adj


def neighborhood(n, r):
    g = [set() for _ in range(n)]
    for v in range(1, n):
        p = 0 if v % 2 else v - 1
        g[p].add(v)
        g[v].add(p)
    all_keys = front = {key(g)}
    for _ in range(r):
        front = set().union(*(brute(graph(k)) for k in front)) - all_keys
        all_keys = all_keys | front
    return all_keys


if __name__ == "__main__":
    n, r = map(int, sys.argv[1:])
    for code in sorted(neighborhood(n, r)):
        edges = ",".join(
            f"{i}-{j}" for i, ns in enumerate(graph(code)) for j in sorted(ns) if j > i
        )
        print(f"{n};{edges}")
