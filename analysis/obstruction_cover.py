"""How much of a non-alpha set do cheap, proved obstructions explain?

Certificates (each a theorem, no search):
  parity  Brinkmann et al. 2012, Cor. 4.2 (analysis/parity.py; same test as parity_block.py)
  diam4   diameter-4 trees that are not caterpillars have no alpha-labeling (Huang-Kotzig-Rosa 1982;
          includes the legs-plus-leaves spider lemma of notes/spiders.md and the comets)
Also reports, for the residue, the most pendant 2-edge legs at one vertex.

Usage: python3 -B analysis/obstruction_cover.py < trees   (lines ending 'n;a-b,...')
Writes one tab-separated row per tree to stdout: parity diam4 legs same diameter.
"""

import sys

from branch_effort import features, parse
from parity import parity_property
from parity_block import blocked


def ecc(g, s):
    d = [-1] * len(g)
    d[s], q = 0, [s]
    for x in q:
        for y in g[x]:
            if d[y] < 0:
                d[y] = d[x] + 1
                q.append(y)
    return d


def diam4_noncat(g):
    d = ecc(g, 0)
    a = d.index(max(d))
    da = ecc(g, a)
    if max(da) != 4:
        return False
    b = da.index(4)
    db = ecc(g, b)
    c = next(v for v in range(len(g)) if da[v] == 2 and db[v] == 2)
    # Caterpillar iff at most two neighbours of the centre have further neighbours.
    return sum(len(g[u]) > 1 for u in g[c]) >= 3


for line in sys.stdin:
    g = parse(line)
    p = blocked(g)
    assert p == parity_property(len(g), [list(x) for x in g])
    same, legs = features(line)
    d = ecc(g, 0)
    diam = max(ecc(g, d.index(max(d))))
    print(int(p), int(diam4_noncat(g)), legs, same, diam, sep="\t")
