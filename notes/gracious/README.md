# Local ordering survives on every tested tree

A graceful tree labeling uses 0 through n−1 once each and realizes every edge difference from 1 through n−1. In a **gracious** labeling, divide the vertices into two classes L and H so that the H end of every edge has the larger label. An α-labeling also requires every H label to exceed every L label across the whole tree. See [Grannell, Griggs and Holroyd](https://grannell.net/Papers/modulargrac.pdf) and [Gallian's survey, page 56](https://www.combinatorics.org/files/Surveys/ds6/ds6v22-2019.pdf#page=56) for the terminology, including near-α.

For any gracious labeling f, give L the values 2f and H the values 2f−1. Zero belongs to L and the largest label to H. The classes have opposite parity, so all vertex labels are distinct, and each old difference d becomes 2d−1. This gives an odd-graceful labeling on the same tree.

## Results

| Input | Checked gracious and odd-graceful | First budget | Second budget | Last budget |
|---|---:|---:|---:|---:|
| 25 vertices, non-α baseline | 36,903 | 34,659 | 2,244 | 0 |
| 26 vertices, non-α baseline | 58,241 | 51,747 | 6,494 | 0 |
| 27 vertices, two-stage leftovers | 169,832 | 136,198 | 33,632 | 2 |

Every input has a checked positive witness. The [27-vertex run](../geometry/results27.md) already accepted 750,895,628 trees by α-labeling. Together these account for all 751,065,460 generated trees for gracious, graceful and odd-graceful labeling. This conclusion uses the generator's coverage and the earlier solver's internal checks. The first two stages did not retain individual certificates. Only the 169,832 residual witnesses at 27 were independently rechecked here. This does not determine which remaining shapes have α-labelings, give a full SEM verification at 27, or establish a record.

The earlier [non-α baselines](../geometry/predictions27-nonalpha.md) include 39 cases at order 25 classified by subtraction. The gracious witnesses stand regardless of their α status. Of 42 baseline trees at least four leaf moves from an α tree, 41 succeeded at the first budget and one at the second.

## The six-move spider

![A checked gracious witness, its odd-graceful conversion and the local order of the two classes](spider.svg)

The only tree six moves from leaving the order-27 solver leftovers is the pure spider with 13 legs of length two, key 16212958658533784. It took 19,874 recursive calls under the first budget. Its hub is 1, a middle vertex is 10 and a tip elsewhere is 22. That pair breaks global separation but is not an edge. The next section rules out an α-labeling on the spider itself. Whether all trees within five moves also lack α remains a separate question.

| Order | Two-stage leftovers | At least eight two-edge legs at one vertex | Share |
|---|---:|---:|---:|
| 25 | 52,174 | 286 | 0.55% |
| 26 | 93,030 | 707 | 0.76% |
| 27 | 169,832 | 1,774 | 1.04% |

Count the maximum over all possible attachment vertices. The group includes trees with other branches. Its growing share alone does not explain the elapsed time. The order-27 run shared hardware with low-priority historical computations.

## A sharp count for the 13-legged spider

For a pure spider with k two-edge legs, complement labels if necessary so that the hub and tips form L. Complementing swaps the classes and preserves the number of inverted pairs. Let x be the hub label and B the sum of the k middle labels. An inversion is a pair with its L label larger than its H label. No such pair is an edge.

**The hub must carry 0 or 1.** Otherwise difference 2k forces a tip 0 beside a middle 2k. Difference 2k−1 would have to reuse that tip or use label 1 beside the same middle. Its only other neighbor is the hub, contradicting x ≥ 2.

Let S = k(2k+1), the sum of all vertex labels and also the sum of all differences. The sum of tip labels is S−B−x. Adding the directed differences on all legs gives

    S = 2B − kx − (S − B − x)
    3B = 2S + (k − 1)x.

The inversion count I is the shortfall of B from the sum of the k largest labels. Each place a middle label moves left past a low label contributes one. Hence

    I = k(3k+1)/2 − B = (k−1)(k−2x)/6.

For k = 13 the only possibilities are 26 inversions at x = 0 or 22 at x = 1. The pictured labeling attains 22, so this minimum is exact. Since α requires zero inversions, this also excludes α. The [small witnesses](comets.csv) attain the smallest integral value allowed by the formula at every k from 3 through 13. No claim of novelty or general attainment is made.

## Checks and reproduction

The [search](../../analysis/gracious.cpp) roots each tree at label zero and adds differences in descending order on the connected frontier, alternating the sign by depth. It tries different roots and frontier orders, skipping equivalent sibling leaves. The budgets in attempts × calls per attempt are 64 × 512, 768 × 1,024 and 16,384 × 4,096. A miss proves nothing. The [checker](../../analysis/gracious_check.py) matches keys back to the original lists, reconstructs edges, recovers the classes from local comparisons, and checks the graceful and odd-graceful conditions directly.

[Depth breakdown](depth.csv) counts one witness per tree. Depth at 27 concerns the solver leftovers. The swaps columns count L labels at least |L| in the chosen witness, a different statistic from pair inversions. Neither statistic is minimized by the search. The SEM column counts cases where reflecting either class about its own midpoint preserves its set of labels. The checker adds one and verifies all resulting edge sums are consecutive. This one conversion succeeded on 1,736 order-27 witnesses. Its failure on the others says nothing about SEM existence.

[Deepest witnesses](deepest.csv) use canonical preorder. [Checksums](SHA256SUMS) cover the local archives in ~/graceful25/gracious.UMcuxj. Each sorted record is an eight-byte little-endian tree key followed by n one-byte gracious labels. Reproduce with the existing alpha and [historical](../geometry/history/README.md) archives, C++17 with OpenMP and Python with NumPy and SciPy.

```sh
nice -n 16 bash analysis/gracious_run.sh
python3 -B analysis/gracious_diagram.py
```
