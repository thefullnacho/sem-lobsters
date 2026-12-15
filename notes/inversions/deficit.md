# Two ways to relax α

We paired every archived non-α tree at orders 7–16 by center key. For each tree, Brinkmann's program minimized the number of missing differences under global separation. A separate exhaustive search minimized the number of low-over-high inversions under gracious labeling, keeping all differences. The two optima may use different vertex assignments.

| α-deficit | I=1 | I=2 | I=3 | I=4 | I=5 | Total |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 907 | 71 | 7 | 0 | 0 | 985 |
| 2 | 0 | 0 | 8 | 4 | 3 | 15 |

Among all same-order pairs with unequal deficit, the higher-deficit tree had strictly higher minimum inversions 4,740 times, tied 23 times and never ranked lower. Each tree can appear repeatedly. Only 15 trees have deficit 2 and none have greater deficit. Orders 7–12 contribute no between-deficit comparisons. The result is descriptive, with no extrapolation to larger orders.

The only overlap is I=3. At order 14, center key 229222824 has four neighbors carrying 0,3,3,3 tips and deficit 1. Key 241591912 has six neighbors carrying 1,1,1,1,1,2 tips and deficit 2. Both require exactly three inversions. A separate [enumerator](../../analysis/deficit_examples.py) checked both minima on both shapes by partitioning labels into low and high sets, assigning the hub and neighbors, then grouping tips. It counts each repeated edge difference after its first appearance.

## Audit

[All 1,000 rows](paired.csv) include a minimum witness in center-key preorder. Input keys came from history.t4xfXA/N.input via leaf_io.key. Distinct counts were checked per order. The [driver](../../analysis/deficit_compare.py) rechecks canonical encoding, gracious validity, pair counts and the degree identity, and runs [Brinkmann's code](../../analysis/multi_alphadeficit.c) individually on each decoded tree. All returned positive deficit. Five separate 30-second attempts on the order-25/26 depth-five shapes with proved inversion minima timed out and are excluded.

The [exact solver](../../analysis/inversion_exact.cpp) fixes the root low by label complementation, which preserves inversions. For each difference in descending order it considers every remaining edge and compatible endpoint assignment, allowing disconnected partial assignments. Fully assigned edges must have distinct positive unused differences. Equal-parent leaves can be ordered by decreasing incident difference by permuting them. With l low vertices, the inversion count equals the sum of low labels minus l(l−1)/2. Filling unassigned low slots with the smallest unused labels gives a lower bound, so branches unable to improve the incumbent are safely skipped. The optimality claim depends on exhaustive search. Checking the saved labels alone establishes upper bounds. A run without sibling symmetry pruning agreed on all 314 trees through order 14.

Recompute from the repository root with Python, NumPy, SciPy, GCC and G++.

```sh
work=$(mktemp -d)
gcc -O3 analysis/multi_alphadeficit.c -o "$work/brink"
g++ -std=c++17 -O3 analysis/inversion_exact.cpp -o "$work/exact"
python3 -B analysis/deficit_compare.py - "$work" 16
cmp "$work/paired.csv" notes/inversions/paired.csv
python3 -B analysis/deficit_examples.py
```

The next test is to look for a reversal or a deficit-2 tree with fewer than three inversions at order 17. Neither pattern was used to select the initial census.

## Orders 17–19: the ordering breaks

Astra extended the census to every archived non-α tree at orders 17, 18 and 19 (744, 1,251 and 2,080 trees). It used Brinkmann's deficits ([driver](../../analysis/higher_deficit.py)) and a faster exact minimizer ([inversion_masks.cpp](../../analysis/inversion_masks.cpp)), then stalled before committing. The minimizer tries candidate low sets in increasing inversion order and returns the first that admits a gracious labeling. Brinkmann's deficit is positive for every tree, so zero is skipped.

| order | (deficit, minimum I): trees | higher | tie | reversal |
|---|---|---:|---:|---:|
| 17 | (1,1) 671, (1,2) 54, (1,3) 5, (2,3) 7, (2,4) 5, (2,5) 1, (2,7) 1 | 10,185 | 35 | 0 |
| 18 | (1,1) 1,132, (1,2) 89, (1,3) 5, (1,5) 1, (2,3) 11, (2,4) 8, (2,5) 3, (2,6) 1, (2,7) 1 | 29,371 | 58 | 19 |
| 19 | (1,1) 1,885, (1,2) 134, (1,3) 17, (1,4) 4, (2,3) 17, (2,4) 13, (2,5) 6, (2,6) 2, (2,7) 1, (3,12) 1 | 81,230 | 341 | 68 |

The first reversal is at order 18. A hub carries five pendant 2-paths and one neighbor with six leaves: `((.)(.)(.)(.)(.)(......))`, key 61847530152. Its α-deficit is 1, but it needs 5 inversions. Eleven deficit-2 trees at the same order need only 3, among them the hub with five pendant 2-paths plus a 2-leaf and a 3-leaf fork (key 61847529896). The [independent enumerator](../../analysis/deficit_examples.py) confirms both values on both shapes. At order 19, four deficit-1 trees need 4 inversions and 17 deficit-2 trees need 3. Those four are `(.((..))((.)(.)(.)(.)(.)(.)))`, `((((.)))(((.)(.)(.)(.)(.)(.))))`, `((.)(.)(.)(...)(...)(...))` and `((.)(...)(...)(...)(...))`.

So minimum inversions and α-deficit agree in direction for almost every pair, but they are different measures. Inversions grow faster on hubs with many leafy forks than the deficit does. The only deficit-3 tree at order 19 is the spider with nine 2-edge legs. Its deficit 3 is taken from the Rosa–Širáň formula, because Brinkmann's program was too slow on it. It needs 12 inversions, exactly the spider identity (k−1)(k−2x)/6 at k = 9 with the hub labeled 0.

### Audit (Claude, 2026-12-14)

- [higher_check.py](../../analysis/higher_check.py) rechecks every saved labeling with no solver code: decode, re-encode, gracious validity, and a direct pairwise inversion count. All 4,075 pass. Keys match the archive one-to-one at each order.
- inversion_masks.cpp as committed reproduces all three .pairs files byte-for-byte after sorting, with 4 OpenMP threads.
- Optimality rests on the exhaustive search. Two variants are rerunning the search: one always places the largest remaining difference first, and one has sibling-symmetry pruning turned off and also tries zero inversions. The largest-first variant agreed on every minimum at orders 18 and 19 (1,251 and 2,080 trees). The unpruned variant agreed on all 110 trees with I ≥ 3 at orders 17–19, including every tree in a reversal. There were 0 disagreements and no timeouts. Order 17 was already covered by Astra's largest-first run (desc17).

Local files and SHA256SUMS are in ~/graceful25/higher.ayw02Q.

```sh
python3 -B analysis/higher_check.py ~/graceful25/higher.ayw02Q ~/graceful25/history.t4xfXA 17 18 19
```

[Order 20 and a proof of the five-inversion jump at 18](order20/README.md) extend this comparison and check the diameter-five pendant-path family separately.
