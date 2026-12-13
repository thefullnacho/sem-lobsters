# Where the two searches agree

The prediction that intermediate symmetry would make trees hardest did not hold up as a general rule. On 25-vertex trees, the original SEM and odd-graceful solvers rank most trees differently. Some difficult cases overlap more often than expected among trees with similar structure. A one-leaf change helps explain why the number of labelings can be a misleading guide to search cost.

## Moving one leaf

Start with two parents that each have two leaves. Move one leaf from one parent to the other. The parents now have three leaves and one leaf. This leaves all interior edges in place. It also changes the number of permutations of leaves at these two parents from 2! × 2! = 4 to 3! × 1! = 6. Each way of distributing labels between the parents now gives 50% more labelings of individually named vertices.

From the test sample we formed 10,907 pairs with 12 leaves and 13 interior vertices. We chose at most one admissible move per input with seed 25, excluding reused shapes. We required identical diameter, the same final interior vertex chosen for the sum constraint, and the same symmetry count after dividing out sibling-leaf permutations. Degrees and the weighted sum equation can still change. This intervention tests the move as a whole.

| Measurement | 2 + 2 | 3 + 1 |
|---|---:|---:|
| Solved within 16,384 draws, seeds 1 through 10 | 87.13% | 82.70% |
| Mean draws, counting a miss at the cap | 5,917 | 6,855 |
| Interior assignments passing the internal sum checks | 407,816 | 402,359 |
| Of these, fraction permitting a completion | 19.25% | 15.67% |
| Completions ignoring swaps of sibling leaves | 279,432 | 203,535 |
| Completions counting those swaps | 4,481,916 | 4,865,514 |

The 3 + 1 trees used 15.9% more draws on average. They took more draws in 7,464 pairs, fewer in 3,432 and the same number in 11, comparing per-tree means. All ten seeds agreed on the direction of the average. Every returned labeling was checked.

The last four rows come from a separate sampling experiment. For each tree we sampled 16,384 assignments of 12 interior labels without replacement within a draw. We repeated with fresh seeds. The same assignments were used for both members of each pair, for 357,400,576 draws per side. For each draw we enumerated all valid choices for the remaining interior label and all completions by allocating free labels to parents. We multiplied each count by the product of factorials of sibling leaf counts to recover named labelings. Counts pool sampled assignments, including possible repeat draws. They are neither exact whole-tree totals nor counts modulo all tree symmetries. Both runs separately showed fewer allocations and more named completions for 3 + 1.

## Full archive

We used the [matched archive](certificate-comparison.md) of 104,636,890 trees. An SEM tree counted as late if the worker passed it beyond alpha and direct search. An odd-graceful tree counted as expensive at 100,000 recorded nodes or more. These are different operational thresholds. A late tree may be dispatched to a construction. A node count can omit previous restarts.

| SEM selection | Trees | Also expensive in odd search | Expected overall | Expected within leaf counts | Expected within all three groups |
|---|---:|---:|---:|---:|---:|
| All late | 295,606 | 2,769 | 2,810 | 552 | 873 |
| Deep search or retry only | 267,130 | 1,559 | 2,539 | 478 | 774 |

There were 994,526 expensive odd-graceful records. Under independence within a group, expected overlap is the product of the two counts divided by group size. We sum these expectations. The three grouping variables are leaf count, symmetry bin and whether any identical non-leaf child branches repeat. The observed overlap is 3.17 times the grouped expectation, or 2.01 times with caterpillar constructions excluded. Most difficult trees were still specific to one solver. These are exploratory associations and the grouped comparison can leave other structural differences unaccounted for.

Symmetry means the number of adjacency-preserving vertex permutations. Root at the centre. With two centres their halves have unequal sizes at odd order, so neither can be exchanged. At each vertex multiply by the factorial of the multiplicity of every identical child subtree. The full census saturates this product at 512 to classify it in bins 0 through 4 (1, 2–7, 8–63, 64–511, 512+). The sample analysis uses the exact product.

[Full counts](shape-census.csv) and [deep-only counts](shape-deep.csv) use sem_late for the indicated selection. sem_retry is the subset reaching final retries.

## How much can shape predict?

The [routing samples](sem-routing.md) each have 100,000 trees. We fit separate gradient boosting regressions on training data and measured R² on log work on the other sample. These are exploratory analyses of previously used datasets. The core solver ran on every tree at 16,384 draws, including misses recorded at the cap. Its high score partly reflects predictable saturation.

| Outcome | Leaves | Leaves and symmetry | Geometry | All |
|---|---:|---:|---:|---:|
| Original SEM initial CPU | .130 | .188 | .214 | .223 |
| Odd-graceful nodes | .004 | .028 | .058 | .063 |
| Capped interior draws | .678 | .741 | .763 | .765 |

Geometry includes leaf count, diameter, maximum degree, sum of squared degrees, number of parents of leaves and largest sibling group. The full model adds separate log symmetry counts for leaf permutations and other symmetries, and counts extra identical non-leaf branches. Interior size equals 25 minus leaf count. It provides no independent information here.

Within each test leaf count, rank each outcome with ties averaged and scale to the unit interval. The pooled correlation of original SEM CPU with odd nodes is only .029. At 12 leaves, lower and upper symmetry quartiles including ties had interior solver success of 97.70% and 62.56%. This comparison motivated the intervention above. Solver order, caps and representation all matter.

## Reproduction

Use the routing scratch directory containing the earlier train and test files, train.25.16384.cpu, both .base files, and ../matched.bin. Set REPO to the repository root. Requires Python, NumPy, SciPy, scikit-learn, GCC and OpenMP. Skip the test timing command if its file already exists. Run the model and paired scripts from the routing directory.

```bash
set -eo pipefail
mkdir -p shapes
g++ -O3 -std=c++17 "$REPO/analysis/sem_core.cpp" -o shapes/core
g++ -O3 -std=c++17 -fopenmp "$REPO/analysis/shape_census.cpp" -o shapes/census
g++ -O3 -std=c++17 -fopenmp "$REPO/analysis/leaf_density.cpp" -o shapes/density
shapes/census < ../matched.bin > shapes/census.csv
shapes/census --deep < ../matched.bin > shapes/deep.csv
python3 "$REPO/analysis/route_time.py" test 25 16384
python3 "$REPO/analysis/shape_features.py"
python3 "$REPO/analysis/shape_models.py"
python3 "$REPO/analysis/leaf_pairs.py" shapes/core
cd shapes
./density < pairs.trees > density.txt
./density 47000000 < pairs.trees > density2.txt
python3 "$REPO/analysis/shape_summary.py"
```

See [recorded results](shape-results.txt).
