"""Structural features of "N;u-v,..." trees, written one row per tree.

Usage: python3 leftover_profile.py TREES_TXT > features.csv
Columns: leaves, diameter, radius, max_degree, branch (vertices of degree >= 3),
support (vertices with a leaf neighbour), max_fan (most leaves on one vertex),
class_small (smaller colour class), shape (path, caterpillar, lobster, other: the tree
left after deleting leaves once is a path, or after deleting them twice),
spine (vertices left after deleting leaves twice), centre_degree (degree of a centre vertex,
the larger one when bicentral).
"""
import sys


def features(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    deg = [len(a) for a in adj]

    def bfs(s):
        dist = [-1] * n
        dist[s] = 0
        q = [s]
        for x in q:
            for y in adj[x]:
                if dist[y] < 0:
                    dist[y] = dist[x] + 1
                    q.append(y)
        return dist

    d0 = bfs(0)
    a = max(range(n), key=d0.__getitem__)
    da = bfs(a)
    b = max(range(n), key=da.__getitem__)
    db = bfs(b)
    diameter = da[b]
    ecc = [max(da[v], db[v]) for v in range(n)]
    radius = min(ecc)
    centre_degree = max(deg[v] for v in range(n) if ecc[v] == radius)
    leaves = [v for v in range(n) if deg[v] == 1]
    fan = [0] * n
    for v in leaves:
        fan[adj[v][0]] += 1
    small = sum(1 for v in range(n) if d0[v] % 2 == 0)
    small = min(small, n - small)

    def strip(alive):
        d = {v: sum(1 for w in adj[v] if w in alive) for v in alive}
        if len(alive) <= 2:
            return alive
        return {v for v in alive if d[v] > 1}

    def is_path(alive):
        if len(alive) <= 1:
            return True
        d = [sum(1 for w in adj[v] if w in alive) for v in alive]
        return max(d) <= 2

    once = strip(set(range(n)))
    twice = strip(once)
    if max(deg) <= 2:
        shape = 'path'
    elif is_path(once):
        shape = 'caterpillar'
    elif is_path(twice):
        shape = 'lobster'
    else:
        shape = 'other'
    return (len(leaves), diameter, radius, max(deg), sum(1 for x in deg if x >= 3),
            sum(1 for x in fan if x), max(fan), small, shape, len(twice), centre_degree)


def main():
    print('leaves,diameter,radius,max_degree,branch,support,max_fan,class_small,shape,spine,centre_degree')
    for line in open(sys.argv[1]):
        n, spec = line.strip().split(';')[:2]
        edges = [tuple(map(int, e.split('-'))) for e in spec.split(',')]
        print(','.join(map(str, features(int(n), edges))))


if __name__ == '__main__':
    main()
