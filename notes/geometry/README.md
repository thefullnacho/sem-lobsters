# How far is an α-labeling?

Take a tree, detach a leaf and attach it elsewhere. Count each distinct resulting shape once and ignore moves back to the same shape. Under this rule, **every 26-vertex tree classified as non-α is within five moves of an α tree**. Four need all five. This empirical result uses the [order-26 SAT classifications](../alpha26.md), whose negative answers still lack independently checked proof logs.

![One route from a hub with eleven two-edge legs and three leaves to a checked alpha tree](route.png)

In this example each step moves one leaf away from a short arm to build a larger branch. The last tree has labels 0 through 25, differences 1 through 25, and every edge crosses the split between 15 and 16. The [route and labels](leaf-route.json) keep vertex identities fixed. The SAT witness was mapped onto the endpoint by graph isomorphism and checked again. The shortest distance depends on the negative classifications along all shorter routes.

## The population map

A point represents an unlabeled tree. A line joins two points one leaf move apart. We enumerated every neighbor of each tree missed by the first two [solver stages](../alpha-pipeline.md), including moves that leave the group. This suffices to compute the following statistics without storing the entire graph of 279,793,450 shapes. The order-25 group mixes positive and negative cases.

| Group | Trees | Connected components | Largest component | Isolated | Moves staying inside |
|---|---:|---:|---:|---:|---:|
| 25 vertices, solver leftovers | 52,174 | 348 | 51,709 | 321 | 49.96% |
| 26 vertices, solver leftovers | 93,030 | 238 | 92,546 | 190 | 49.68% |
| 26 vertices, non-α | 58,241 | 73 | 58,065 | 70 | 52.65% |

The last column weights each directed pair equally. The non-α group has 909,174 internal undirected edges. Even after restricting attention to the 72,151 SAT inputs and shuffling outcomes within groups matched on diameter, leaf count, maximum degree and maximum two-edge legs at any vertex, 199 shuffles gave only 789,957 to 795,808 internal edges. This comparison tests clustering conditional on those features and selection for SAT. Other structural features could explain it.

Remove trees with a neighbor outside the group, then repeat. The round of removal gives the shortest distance to the outside. At 26 all trees outside the non-α group have positive classifications.

| Moves to leave | 25 leftovers | 26 leftovers | 26 non-α |
|---:|---:|---:|---:|
| 1 | 49,638 | 88,658 | 55,142 |
| 2 | 2,350 | 4,054 | 2,842 |
| 3 | 168 | 288 | 232 |
| 4 | 16 | 26 | 21 |
| 5 | 2 | 4 | 4 |

## Does the hourglass repeat?

![Counts by diameter compared with rates after dividing by all shapes at that diameter](population.png)

Diameter is the number of edges on a longest path. A leaf move changes it by at most one. All three groups narrow at diameter 7 between peaks at 6 and 8. Of all splits by diameter, the cut between 7 and 8 has the lowest conductance in each group. Conductance here divides crossing edges by the smaller sum of internal graph degrees on either side. The values are 0.0750, 0.0631 and 0.0902 in table order.

Yet the local dip disappears after dividing by all trees of each diameter. At diameters 6, 7 and 8 the non-α shares are 2.20%, 0.200% and 0.071%. A repeated dip in counts alone cannot establish a universal bottleneck. These are exploratory cuts along one coordinate. Other ways of moving between trees may give different results. The plot shows diameters 4 through 12, with all populated layers in the [data](leaf-layers.csv).

## Where SAT spent time

| Fraction of neighbors also non-α | Trees | Median seconds | 90th percentile |
|---|---:|---:|---:|
| Below 25% | 4,913 | 7.32 | 65.62 |
| 25% to below 50% | 21,428 | 1.89 | 12.23 |
| 50% to below 75% | 18,950 | 0.78 | 3.55 |
| 75% to below 100% | 9,851 | 0.63 | 2.00 |
| 100% | 3,099 | 0.29 | 0.83 |

Within the same four-feature groups of at least ten non-α trees with variation in both measures, 932 of 1,028 had negative Spearman correlation between internal neighbor fraction and elapsed time. The median correlation was −0.387. This is a retrospective association for this solver. Neighboring observations are dependent.

A quantity available before SAT is the fraction of neighbors also handed to SAT. Among 3,795 trees with every neighbor handed to SAT, all came back UNSAT. Among 7,779 below 25%, only 2,574 did. These [timings](leaf-time.csv) include both outcomes. Test this signal on another order before using it for scheduling. It cannot certify absence.

## Reproduction

Use the existing local archives, NumPy, SciPy, NetworkX, Matplotlib and an OpenMP C++17 compiler. From the repository root run the following in a fresh scratch directory via the subshell.

```sh
repo=$PWD
work=$(mktemp -d)
g++ -std=c++17 -O3 -march=native -fopenmp -Wall -Wextra -Werror analysis/leaf_map.cpp -o "$work/map"
OMP_NUM_THREADS=2 python3 analysis/leaf_check.py "$work/map"
(
  cd "$work" || exit 1
  for n in 25 26; do
    OMP_NUM_THREADS=8 ./map < "$HOME/graceful25/alpha/full$n/left.txt" > "$n.bin"
  done
  python3 "$repo/analysis/leaf_report.py" "$HOME/graceful25/alpha" > report.txt
  python3 "$repo/analysis/leaf_plot.py"
)
```

The map uses balanced binary encodings rooted at tree centers. Removing equivalent leaves gives the same set of reattachments. The checker independently reconstructs complete graphs through order 10 via shared leaf-deleted shapes and verifies diameter totals through 14 against direct enumeration. The report checks every 2,003rd input with direct Python moves, unique keys, reciprocal edges and all SAT joins. [Run summary](report.txt).

[Order-27 predictions and frozen scorer](predictions27.md)

[Order-26 subtraction and repeated branches](subtract26.md)

[Seven-branch check on the order-25 baseline](repeat-check.md)

[Animated history from 7 through 26 vertices](history/README.md)
