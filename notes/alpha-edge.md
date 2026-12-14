# A capped edge-first alpha solver

[alpha_edge.cpp](../analysis/alpha_edge.cpp) searches for an alpha-labeling edge value by edge value, then emits graceful, odd-graceful and SEM labelings from it, all verified in the program. On 100,000 held-out order-25 trees it resolved **99,936** in 13.5 CPU seconds, about **0.135 ms per tree**, 1.2 s wall on 32 threads. A separate Python pass re-checked all three labelings for every one. Of the 64 left, Brinkmann's exact program showed at least 35 have no alpha-labeling at all.

## How it searches

The lower colour class takes labels 0..λ and the upper class λ+1..m. Each step picks an unused edge value d, a pair (a, a + d), and an edge to carry it, labeling whichever endpoints are still free. A labeled vertex fixes its other edges' values at once, and a repeated value cuts the branch. Leaves hanging from one vertex are interchangeable, so only the first free one is tried on either side.

- **Order 0** takes values in the fixed order m, 1, m − 1, 2, … as in [Brinkmann's program](../analysis/multi_alphadeficit.c). Nodes are cheap.
- **Order 1** takes the value with the fewest placements, giving fewer nodes at about three times the cost per node.
- **One orientation is enough.** Complementing labels swaps the classes, so both orientations hold the same labelings. Restarts alternate them anyway, and from the second attempt on they rotate the label and vertex scans by key-seeded offsets.
- **Short restarts beat long runs.** Search effort is heavy-tailed. On training data the median solved tree took 2,342 nodes and the 99th percentile 424,138.

## Choosing the settings

All tuning used the first 20,000 keys of the training split from the [start-rule study](start-rules.md), which excludes the earlier pilot rows and the triple-hard cases. [Every configuration tried](alpha-edge-runs.txt).

| Setting (cap, order, restarts) | Unresolved of 20,000 | CPU seconds |
|---|---:|---:|
| 1,000,000 nodes, order 1, one attempt | 79 | 86.87 |
| 1,000 nodes, order 1, 128 restarts | 17 | 5.13 |
| 1,000 nodes, order 1, 512 restarts | 15 | 5.87 |
| 300 nodes, order 0, 128 restarts, then 1,000 / 1 / 512 on leftovers | 15 | 3.01 |

The two-stage rule was fixed before the held-out run. Brinkmann's program on the 15 tuning leftovers found 9 with deficit 1, 5 with an alpha-labeling and 1 unresolved within 30 seconds. Several of those alpha-trees also took Brinkmann's exhaustive search seconds.

## Held-out test

| Stage | Trees in | Resolved | CPU s | Wall s |
|---|---:|---:|---:|---:|
| 300 nodes, order 0, 128 restarts | 100,000 | 99,693 | 10.10 | 0.39 |
| 1,000 nodes, order 1, 512 restarts | 307 | 243 | 3.37 | 0.81 |

Of the 64 left, Brinkmann (30 s cap each) found 34 with deficit 1, 1 with deficit 2, 22 with an alpha-labeling and 7 unresolved. So the solver missed at most 29 of the roughly 99,965 alpha-trees, about 0.03%. At least 35 per 100,000 random order-25 trees are not alpha-trees. That residue is where the three problems genuinely part ways.

On the hard sets, before the restart changes, a single 100,000-node attempt in order 1 solved all 103 alpha cases among the triple-hard trees. It also solved 22,587 of the 22,819 alpha-trees in the November SEM retry set in 2.8 s wall.

## Where it stands against the tuned solvers

Per problem, the dedicated solvers are still faster. The ordinary graceful search averages about 4 µs per tree on this machine, and the guided SEM solver about 43 µs per trial in the [fan study](fan-study.md). This solver costs about 135 µs per tree but returns all three labelings from one search with no per-problem tuning. At this rate, search alone for all 279,793,450 trees of order 26 is about 10.5 CPU hours, roughly 20 minutes on 32 threads, before tree generation, I/O and the non-alpha fallback. Those were not measured.

## Limits

- **Order 25 only.** The code uses 32-bit masks and the 50-bit key format.
- **The fallback is unmeasured.** Unresolved means unresolved within the caps, not proven non-alpha. Leftovers need the existing per-problem solvers, and that combined pipeline has not been timed.
- **Timings vary with load.** Solve counts and node counts reproduce exactly for a given key, cap and restart count.

## Reproduction

```bash
g++ -O3 -march=native -std=c++17 -fopenmp analysis/alpha_edge.cpp -o bin/alpha_edge
bin/alpha_edge 300 0 128 labels < test.keys > stage1.csv
python3 -c "import csv,numpy as np; np.array([int(r['key']) for r in csv.DictReader(open('stage1.csv')) if r['status']=='0'],dtype='<u8').tofile('left.keys')"
bin/alpha_edge 1000 1 512 labels < left.keys > stage2.csv
```

Keys are native little-endian uint64. test.keys and train.keys come from analysis/start_sample.py. Outputs are in ~/graceful25/alpha.
