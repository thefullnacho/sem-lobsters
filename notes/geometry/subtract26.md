# What remains after removing familiar shapes?

Using the completed order-26 archive, all 25 non-α trees at least four leaf moves from any α tree have a vertex with seven or more identical branches of size at least two. This description was selected **after inspecting the exceptions**. It is a candidate for replication, independent of the [frozen solver predictions](predictions27.md). Only 25 of the 2,924 non-α trees satisfying it are this deep.

## What the exceptions share

Twenty-three of the 25 have eight or more two-edge legs at one vertex. The other two have diameter four and a degree-nine center. A fork here is one child of the center with two leaf children.

| Canonical key | Forks | Two-edge legs | Direct leaves | Moves to α |
|---|---:|---:|---:|---:|
| 3842356824939112 | 8 | 0 | 1 | 4 |
| 4053463057472104 | 7 | 2 | 0 | 4 |

The second shape can be reached from the first in one move. Transfer a leaf from one fork to the direct leaf. The old fork becomes a two-edge leg and the direct leaf starts another one.

Delete any vertex and root each remaining component at its former neighbor. Seven equal components of size four would require at least 29 vertices. Thus the only repeated nontrivial branches to test here are a two-edge leg, a three-edge path or a fork. Count repetitions of a single type at one vertex. Plain leaves do not qualify.

## Sensitivity checks

[Brinkmann et al., Theorem 1.2 and Appendix A](https://dmtcs.episciences.org/articles/569/download) distinguish a sufficient bound from numerical agreement. At 26, the condition 26 ≥ k² + k gives k ≤ 4 for maximum degree 26 − k. This covers only one of our negatives. The wider cutoff of 14 probes the parallel degree columns at orders 25 and 26. Equal counts alone do not identify corresponding trees or prove matching geometry.

| Removed from the 58,241 negatives | Remaining | Moves staying in | Largest component | Minimum diameter cut | Farthest from α |
|---|---:|---:|---:|---|---:|
| Nothing | 58,241 | 52.65% | 99.70% | 7 to 8 | 5 |
| Maximum degree ≥ 22 | 58,240 | 52.65% | 99.70% | 7 to 8 | 5 |
| Maximum degree ≥ 14 | 57,055 | 52.49% | 99.75% | 7 to 8 | 5 |
| Maximum degree ≥ 14 or diameter four | 55,535 | 51.73% | 99.74% | 7 to 8 | 5 |
| Eight or more legs | 57,541 | 52.21% | 99.69% | 7 to 8 | 4 |
| Seven or more identical nontrivial branches | 55,317 | 51.16% | 99.64% | 7 to 8 | 3 |

Rows start independently from the full set. Wider removals can change the split. Excluding every tree with six or more legs alone moves the minimum to 6 to 7. See [all filters](subtract26.csv).

Distances to α use the original full graph. The checker compares simultaneous boundary removal with a breadth-first search from every boundary tree. After filtering, the other metrics use the induced set and the same [definitions](README.md). Removed trees count as exits. For instance after the combined degree and diameter cut, leaving the retained set takes at most three moves, but one remaining tree still needs five moves to reach α. In the CSV, exit_max and alpha_max distinguish these questions.

Run after generating the order-26 neighbor binary per the [map instructions](README.md).

```sh
python3 analysis/leaf_subtract.py ~/graceful25/alpha/full26 ~/graceful25/geometry/26.bin > subtract26.csv
```
