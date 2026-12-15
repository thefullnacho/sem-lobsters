"""Proved certificates that a tree has no alpha-labeling, checked before any search.

Each test is a theorem, so a hit decides the tree without a solver:
  parity   Brinkmann et al. 2012, Cor. 4.2 (same test as parity_block.py)
  diam4    a diameter-4 tree that is not a caterpillar (Huang, Kotzig, Rosa 1982)
  pendant  the diameter-5 pendant-path theorem of notes/diameter5.md: a center whose
           other neighbours are leaves and forks (vertices whose other neighbours are
           all leaves), plus one pendant path c-p-q-r, with >= 3 forks, or exactly 2
           forks each carrying >= 2 leaves

reason(g) returns the name of the first test that fires, or None. g is an adjacency
list (lists or sets). Usage as a filter:
  python3 -B analysis/alpha_prefilter.py < trees > undecided 2> decided
Decided lines go to stderr as 'UNSAT;0;<reason>;<line>'.
"""

import sys

from parity_block import blocked


def _bfs(g, s):
    d = [-1] * len(g)
    d[s], q = 0, [s]
    for x in q:
        for y in g[x]:
            if d[y] < 0:
                d[y] = d[x] + 1
                q.append(y)
    return d


def diam4_noncat(g):
    d = _bfs(g, 0)
    a = d.index(max(d))
    da = _bfs(g, a)
    if max(da) != 4:
        return False
    b = da.index(4)
    db = _bfs(g, b)
    c = next(v for v in range(len(g)) if da[v] == 2 and db[v] == 2)
    return sum(len(g[u]) > 1 for u in g[c]) >= 3


def pendant(g):
    for c, adj in enumerate(g):
        for p in adj:
            if len(g[p]) != 2:
                continue
            (q,) = [x for x in g[p] if x != c]
            if len(g[q]) != 2:
                continue
            (r,) = [x for x in g[q] if x != p]
            if len(g[r]) != 1:
                continue
            others = [u for u in adj if u != p]
            if any(len(g[t]) != 1 for u in others for t in g[u] if t != c):
                continue
            forks = sorted(len(g[u]) - 1 for u in others if len(g[u]) > 1)
            if len(forks) >= 3 or (len(forks) == 2 and forks[0] >= 2):
                return True
    return False


TESTS = (("parity", blocked), ("diam4", diam4_noncat), ("pendant", pendant))


def reason(g):
    for name, test in TESTS:
        if test(g):
            return name
    return None


def parse(line):
    n, edges = line.strip().split(";")[-2:]
    g = [[] for _ in range(int(n))]
    for e in edges.split(","):
        a, b = map(int, e.split("-"))
        g[a].append(b)
        g[b].append(a)
    return g


if __name__ == "__main__":
    for line in sys.stdin:
        if not line.strip():
            continue
        r = reason(parse(line))
        if r:
            print(f"UNSAT;0;{r};{line.strip()}", file=sys.stderr)
        else:
            print(line.strip())
