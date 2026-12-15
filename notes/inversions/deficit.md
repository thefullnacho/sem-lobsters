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
