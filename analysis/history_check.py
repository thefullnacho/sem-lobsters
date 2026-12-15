"""Compare centroid generation to independent NetworkX trees at small orders."""

import subprocess
import sys
from collections import Counter

import networkx as nx
import numpy as np
from diameter_counts import count
from history_ball import graph
from leaf_io import key

for n in range(7, 15):
    keys = np.frombuffer(subprocess.check_output([sys.argv[1], str(n)]), dtype="<u8")
    generated = {key(graph(int(k))) for k in keys}
    trees = list(nx.nonisomorphic_trees(n))
    reference = {key([set(t[i]) for i in range(n)]) for t in trees}
    assert len(generated) == len(keys) == len(trees) and generated == reference
    assert count(n) == Counter(map(nx.diameter, trees))
print("Free shapes and diameter counts agree at 7 through 14.")
