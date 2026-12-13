"""Run under fans/ next to matched.bin and routing/. Never read archived costs."""

import math
import random
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

import numpy as np
from shape_features import features


def decode(key):
    stack = []
    edges = []
    n = 0
    for bit in bin(key)[2:]:
        if bit == "1":
            if stack:
                edges.append((stack[-1], n))
            stack.append(n)
            n += 1
        else:
            stack.pop()
    if stack or n != 25:
        raise ValueError("bad shape")
    return edges


def line(edges):
    return "25;" + ",".join(f"{a}-{b}" for a, b in edges)


def pivot(d):
    return min(
        (i for i, x in enumerate(d) if x > 1), key=lambda i: math.gcd(d[i] - 1, 24)
    )


archive = np.memmap("../matched.bin", dtype="uint64", mode="r").reshape(-1, 3)
used = set(np.load("../routing/shapes/features.npy")[:, 0].astype(int))
used.update(
    features(t)[0]
    for t in Path("../routing/shapes/pairs.trees").read_text().splitlines()
)
sample = random.Random(79131)
moves = random.Random(91117)
size = Counter()
kinds = [(2, 2), (2, 3), (3, 3)]
with open("fresh", "x") as f, open("moves", "x") as p, open("groups", "x") as g:
    for i in sample.sample(range(len(archive)), 200000):
        key = int(archive[i, 0])
        if key in used:
            continue
        edges = decode(key)
        d = [0] * 25
        for a, b in edges:
            d[a] += 1
            d[b] += 1
        leaves = d.count(1)
        if not 10 <= leaves <= 15:
            continue
        if size["fresh"] >= 12000 and (
            leaves == 15 or all(size[leaves, k] >= 200 for k in kinds)
        ):
            continue
        raw = line(edges)
        before = features(raw)
        if before[0] != key:
            raise ValueError("round trip")
        used.add(key)
        if size["fresh"] < 12000:
            print(raw, file=f)
            size["fresh"] += 1
            continue
        parents = defaultdict(list)
        for a, b in edges:
            if d[b] == 1:
                parents[a].append(b)
        options = list(permutations(parents, 2))
        moves.shuffle(options)
        for a, b in options:
            k = len(parents[a]), len(parents[b])
            if k not in kinds or size[leaves, k] >= 200:
                continue
            new = d.copy()
            new[a] -= 1
            new[b] += 1
            if pivot(d) != pivot(new):
                continue
            changed = line([(b if y == parents[a][0] else x, y) for x, y in edges])
            after = features(changed)
            if after[0] in used or before[8] != after[8] or before[2] != after[2]:
                continue
            used.add(after[0])
            print(raw, changed, sep="\n", file=p)
            print(leaves, *k, file=g)
            size[leaves, k] += 1
            break
        if sum(size.values()) == 15000:
            break
print(size)

# Independent confirmation, no leaf restriction. Exclude all prior sampled keys.
Path("second").mkdir(exist_ok=True)
with open("second/confirm", "x") as f:
    total = 0
    for i in random.Random(720513).sample(range(len(archive)), 40000):
        key = int(archive[i, 0])
        if key in used:
            continue
        raw = line(decode(key))
        if features(raw)[0] != key:
            raise ValueError("round trip")
        print(raw, file=f)
        total += 1
        if total == 25000:
            break
    if total != 25000:
        raise ValueError(total)
