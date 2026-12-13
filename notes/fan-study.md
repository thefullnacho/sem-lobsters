# Leaf concentration and guided SEM search at order 25

## A fresh test

The experiment compares the current interior search with two guides. All stop at the first validated solution or 16,384 draws. In the unrestricted confirmation sample, 25,000 new shapes were tried on each of three seeds. Every seed used the same tree order in all three modes.

| Mode | Successful trials out of 75,000 | Total thread CPU seconds | Trees missed on all seeds |
|---|---:|---:|---:|
| 0. Original interior search | 45,044 | 61.393 | 7,093 |
| 1. Guide by unused sums | 74,621 | 4.174 | 9 |
| 2. Also prefer room for leaves | 74,781 | 3.233 | 8 |

Mode 2 used 22.6% less CPU than mode 1. It gained 268 trials and lost 108. The larger improvement over mode 0 comes from the whole proposal algorithm, including its traversal order and fast lookup for the final interior label. The result describes the standalone solver on this sample. A draw differs across modes and CPU measurements exclude generation, verification and fallback.

Mode 1 removes the final interior vertex, then visits each remaining component parent first. Each draw guesses a 24-sum window beginning from 10 through 18. Every new interior edge must use a distinct sum in that tentative window. The weighted sum equation then determines the true window for each admissible pivot. All interior edges and leaves must satisfy the true window. The guess restricts the search and can exclude solutions. A miss never certifies impossibility.

Mode 2 adds a choice for parents with at least two leaves. Sample two candidate labels, score each by the number of unused labels that could attach as leaves under the tentative sums, and prefer the larger score. This is an estimate. The exact capacity check already existed in the old leaf search.

A first sample of 12,000 trees restricted to 10 through 15 leaves, five seeds, showed the same direction. On the unrestricted sample, an independent sequential replay of seed 401 in order 2, 1, 0 reproduced the same labels and counters and took 1.059, 1.330 and 19.933 thread CPU seconds respectively. On the eight trees mode 2 missed on all seeds, alpha solved zero and the existing direct search solved all eight (300 nodes per attempt, 200 alpha and 100,000 direct attempts, seeds 1 and 100001). These eight required a separate fallback test.

All outputs were checked against the input edges, label permutation and consecutive sums in Python and every successful trial also passed tree_cert. The program resets the RNG for each tree. Repeated seeds are paired comparisons on the same shapes, not independent new trees. Both samples use a centre-rooted decoding of the matched archive rather than the worker's original edge ordering. No full enumeration speedup is claimed.

## What changes after a leaf moves?

We selected 200 pairs in each of 15 groups. The trees had 10 through 14 leaves. We moved one leaf in three ways per leaf count, from 2+2 to 1+3, 2+3 to 1+4, or 3+3 to 2+4. Interior edges, diameter, pivot and symmetry count after dividing out leaf permutations are fixed. The degrees and weighted sum may change. The first admissible randomized move for a still-open group was retained, excluding reused shapes. These are matched interventions on eligible trees.

For each pair two streams of 16,384 draws sampled identical partial interior assignments on both sides. Every allowable final pivot label was tried. Conditional on the interior checks passing, every remaining allocation to leaf parents was enumerated. The shortage test was recorded without pruning and checked against the exhaustive completion result.

| Pooled counts | Before | After |
|---|---:|---:|
| Interior assignments passing internal checks | 245,366 | 241,906 |
| At least one parent with too few usable leaf labels | 5.40% | 8.08% |
| At least one complete solution | 29.35% | 24.60% |
| Allocations ignoring permutations of sibling leaves | 730,584 | 514,813 |

The shortage rate rose in all 15 groups. The total allocation count fell in 13 of 15. The other two groups had only four and 54 initial allocations. More concentrated trees had fewer viable sampled assignments in 1,554 pairs, the same number in 929 and more in 517. A single-parent shortage accounts for only a fraction of failures. Parents can compete for the same labels or sums. Totals pool sampled assignments and favor groups with more eligible assignments. They are not exact whole-tree counts or a monotonicity theorem.

## Reproduction

Use an empty directory beside matched.bin and routing/ from the [shape study](shape-study.md), with REPO pointing at this checkout. Sampling excludes both earlier routing samples and the prior leaf pairs. The summary file contains per-group and per-seed results. The first four pairs of counts on each group row correspond to eligible interiors, viable interiors, allocations, and parent shortages, each before and after.

```bash
set -eo pipefail
python3 "$REPO/analysis/fan_sample.py"
g++ -std=c++17 -O3 -fopenmp "$REPO/analysis/leaf_density.cpp" -o density
g++ -std=c++17 -O3 -march=native "$REPO/analysis/fan_search.cpp" -o trial
for seed in 87000000 88000000; do
    ./density "$seed" --fans < moves > "counts$seed"
done
for seed in 41 73 107 149 193; do
    for m in 0 1 2; do ./trial "$seed" 16384 "$m" < fresh > "run.$seed.$m"; done
done
for seed in 401 719 991; do
    for m in 0 1 2; do ./trial "$seed" 16384 "$m" < second/confirm > "second/run.$seed.$m"; done
done
python3 "$REPO/analysis/fan_report.py"
```

[Recorded measurements](fan-results.txt). Timings vary with hardware and concurrency. The original trials ran in parallel across modes and seeds.
