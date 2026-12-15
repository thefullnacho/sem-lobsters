# Leaf moves and gracious inversions at orders 25 and 26

For each non-α tree, count low-class labels exceeding high-class labels, one per inverted pair. Write I for that count and D for the shortest leaf-move distance to α. Every valid witness gives an upper bound on the minimum I. An α-labeling would attain zero.

![First and improved witnesses](comparison.png)

## Equal search budgets

All 95,144 trees retained their original checked witness and got up to 104 deterministic randomized restarts of 384 DFS calls each, stopping at I=1. These are equal additional budgets. The original witnesses had varying search costs. Medians of the better of the two results follow.

| D | Trees at 25 | Median I | Trees at 26 | Median I |
|---|---:|---:|---:|---:|
| 1 | 34,939 | 9 | 55,142 | 10 |
| 2 | 1,801 | 11 | 2,842 | 12 |
| 3 | 146 | 13 | 232 | 14 |
| 4 | 15 | 15 | 21 | 15 |
| 5 | 2 | 19 | 4 | 19.5 |

[Summary](summary.csv) gives medians including maximum degree, maximum pendant two-edge legs at one vertex and number of internal vertices. Median leg counts rise from 2 to 4 to 7 to 9 to 11.5 at 25 and 2 to 4 to 7 to 9 to 11 at 26.

Compare every D≥2 tree with every D=1 tree in its order, scoring 1 if the deeper tree has larger common-budget I, ½ for ties, 0 otherwise. Each eligible pair weighs equally. These are descriptive comparisons with repeated trees.

| Required matches | Pairs at 25 | Score | Pairs at 26 | Score |
|---|---:|---:|---:|---:|
| None | 68,620,196 | 64.15% | 170,885,058 | 61.22% |
| Legs | 9,251,042 | 60.73% | 23,116,952 | 57.74% |
| Legs, maximum degree, internal count | 227,518 | 52.10% | 529,891 | 48.24% |

The advantage largely disappears among comparable shapes. Matching also discards most pairs. These data cannot distinguish a structural explanation from solver bias or establish trends in true minima.

## Deep search

All 420 trees at D≥3 received a separate 16,384-restart run including the first 104 restarts. [Best labels and bounds](deep.csv) include all 420. Across both searches 72,711 original witnesses improved. The 935 witnesses reaching one inversion are optimal conditional on the non-α classifications. The following five exact minima have direct mathematical lower bounds.

| Order | Every D=5 shape | Minimum I |
|---|---|---:|
| 25 | 11 two-edge legs and 2 direct leaves | 15 |
| 25 | 12 two-edge legs | 22 |
| 26 | 11 two-edge legs and 3 direct leaves | 15 |
| 26 | 12 two-edge legs and 1 direct leaf | 19 |
| 26 | 11 two-edge legs and a fork with two tips | 15 |
| 26 | 11 two-edge legs and one three-edge leg | 1 to 13 |

At each order the maximally legged spider wins strictly within D=5. Whether it wins across all depths is open.

## Why the bounds work

Let m be the number of edges, S=m(m+1)/2, L the low class of size l and H the high class. The sum of all labels and the sum of all differences both equal S. Counting smaller high labels for each low vertex gives I = sum_L f − l(l−1)/2. Expanding the differences by vertex gives

    2I = sum_H (deg−1)f − sum_L (deg−1)f − l(l−1).

We checked this against pair counts on every retained and proposed witness.

For diameter four, complement if needed to put the center in L (this preserves I). Its label is x, its degree h, and H consists of its neighbors. Let B be the sum of high labels, M=h(2m−h+1)/2, and Z=sum_H (deg−2)f. Then I=M−B. All other low vertices are leaves, so expanding the differences gives 3B=2S+(h−1)x−Z. Thus

    3I = 3M − 2S − (h−1)x + Z.

The x largest differences require low endpoints below x. Those endpoints are leaves, hence distinct. Their labels must be 0 through x−1. The differences sum to xm−x(x−1)/2, so all x high endpoints have label m. They share a single neighbor. Consequently x cannot exceed that neighbor's number of tips.

Enumerate x and the degree of the vertex labeled m subject to that restriction. Bound Z below by assigning the largest remaining labels to negative weights and the smallest labels above x to positive weights, in reverse weight order. Relax all other constraints. Round the resulting bound on I upward. With all weights zero the numerator must divide by three exactly, excluding incompatible x. Minimize over cases. Equality with a checked witness certifies optimality. The diameter-five tree falls outside this argument.

## Reproduction

Run `bash analysis/inversions_run.sh` using the saved gracious and history archives. The driver recomputes depths, checks metadata, and writes into a new temporary directory. Both inputs use leaf_io center keys. Each key is decoded and re-encoded, and the sorted keys must agree without duplicates. The solver explores connected descending differences and can miss solutions. The checker verifies labels and differences independently. The local all.csv SHA-256 is `ef190ae73b6e4411aa0b8cea0ee51e3404b3d610fb44a6674916c3da5b7ac33d`. Order 25 inherits the count-based classification of three remaining timeouts.

## Order 27 forecast, frozen before scoring these comparisons

Use only the final non-α set with recomputed D, the original archived gracious witnesses for those keys, and the 104-restart common score from this commit. Prior order-27 leftover geometry and spider witnesses were already known. These forecasts concern the new comparisons only.

1. Median common I strictly increases from D=1 to 2 to 3.
2. Unmatched pair score lies in [0.57, 0.67].
3. Fully matched pair score lies in [0.45, 0.55].

Grade separately. Outside the interval or a failed strict inequality is a miss. Missing groups or incomplete classification leave that test unscored.

## Order 27 forecast: scored 2026-12-15

**Inputs.**
- **The final non-α set:** 92,696 trees ([results27.md](../geometry/results27.md)).
- **D, recomputed.** From that set's leaf-move map, built by the pinned mapper at `16940534`. The depth counts 87,667 / 4,620 / 372 / 32 / 4 / 1 equal the scored escape shells.
- **Witnesses.** The archived gracious witnesses come from `27.gracious`, with SHA-256 checked against the frozen `notes/gracious/SHA256SUMS`. For every key, the shape columns and move count agree with the archived `27.meta`; only depth is recomputed.
- **Search.** The 104-restart search from `inversions.cpp` at the freeze commit gave 88,069 improved results in 134 s.

**Driver.** [inversions27.py](../../analysis/inversions27.py) imports only code from `6af7ba5`, and its pair score repeats `inversion_report.py`. An independent recount of the pair scores agrees exactly. Outputs and SHA256SUMS are in ~/graceful25/inv27.

| D | Trees | Median first I | Median common I |
|---|---:|---:|---:|
| 1 | 87,667 | 18 | 12 |
| 2 | 4,620 | 19 | 14 |
| 3 | 372 | 22 | 16 |
| 4 | 32 | 25 | 17 |
| 5 | 4 | 26 | 20 |
| 6 | 1 | 22 | 22 |

| Forecast | Order 27 | Verdict |
|---|---|---|
| 1. Median common I strictly increases from D=1 to 2 to 3 | 12 < 14 < 16 | hit |
| 2. Unmatched pair score in [0.57, 0.67] | 440,877,343 pairs, 60.05% | hit |
| 3. Fully matched pair score in [0.45, 0.55] | 1,278,690 pairs, 46.65% | hit |

All three hit.

**The matched score keeps falling:** 52.10% at 25, 48.24% at 26, 46.65% at 27. Within shapes matched on legs, maximum degree and internal count, deeper trees now need fewer common-budget inversions slightly more often than more. That leans toward the escape-distance effect being mostly a shape effect. It is only descriptive: the I values are upper bounds from a fixed budget, not minima.

**One fact went outside the frozen run.** The single D=6 tree has common I = 22, the same as the 13-legged spider's proved minimum in [the gracious note](../gracious/README.md). Its identity was not checked as part of this scoring.
