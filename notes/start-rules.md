# Choosing graceful search starts in advance at order 25

A fixed list of starts, chosen on training and validation trees, cut ordinary graceful search CPU by **35.1%** on 100,000 held-out order-25 trees. It solved 99.98% of them before any fallback, against 98.70% for the current first attempt. This applies to the ordinary graceful solver in [graceful25.cpp](../analysis/graceful25.cpp) only. The odd-graceful and SEM workers are unchanged.

## Held-out test

Each mode ran the same 100,000 test trees five times in blocks of 500, with the mode order rotated per block and repeat. Every labeling was verified inside the benchmark. CPU is thread CPU time summed over blocks.

| Test mode | Solved by planned starts | Calls per tree | CPU vs current | Faster blocks |
|---|---:|---:|---:|---:|
| 0: current (centre root, ascending, 4,096 calls) | 98.70% | 341.8 | 1.000 | |
| 1: root vertex 24, descending | 99.12% | 277.7 | 0.852 | 949 / 1,000 |
| 2: root vertex 23, descending | 99.12% | 277.6 | 0.840 | 959 / 1,000 |
| 3: learned tree predicting calls | 99.13% | 283.4 | 0.958 | 650 / 1,000 |
| 4: learned tree predicting a quick solve | 98.79% | 293.2 | 1.023 | 420 / 1,000 |
| **10: twelve-start list, 256 calls each** | **99.98%** | **195.8** | **0.649** | **1,000 / 1,000** |

Trees the planned starts miss fall back to the existing pipeline: centre root ascending at 4,096 calls, then the 25 reroots, then random trials. Vertex numbers are preorder indices from the canonical centre, so vertex 24 is always a leaf.

The absolute cost is small. The current order averages about 4 µs of CPU per tree on this machine, so the full order-25 graceful run is minutes either way. The result matters as evidence that the start is most of the difficulty, not as a speedup worth deploying.

## The list

The cap-256 list is `46, 1, 31, 16, 13, 0, 26, 21, 10, 11, 39, 28`, where start = 2 × root + order and order 0 is descending, 1 ascending. On the test scan the first six behave as follows.

| Step | Root, order | Root is a leaf | Solves within 256 | Cumulative |
|---|---|---:|---:|---:|
| 1 | 23, descending | 51.9% | 75.4% | 75.4% |
| 2 | 0 (centre), ascending | 0% | 70.6% | 93.2% |
| 3 | 15, ascending | 46.5% | 67.4% | 97.4% |
| 4 | 8, descending | 43.1% | 62.5% | 98.9% |
| 5 | 6, ascending | 42.2% | 66.6% | 99.5% |
| 6 | 0 (centre), descending | 0% | 53.1% | 99.7% |

Each start alone solves well over half the trees, but the failures differ between starts, so a short list of cheap attempts beats one long attempt. That is the main finding. Short capped tries from different roots are complementary. Matching the best start per tree after the fact would average 33.7 calls on validation, against 195.8 for the list, so most of the possible gain is still unclaimed.

The learned trees (depth 6, at least 2,500 rows per leaf) picked one start per tree from 12 vertex features. They did little better than always using vertex 24, and the quick-solve target was slower than the current rule. These features do not identify the right start per tree.

## How the rule was chosen

1. `start_sample.py` drew 250,000 rows from the paired inventory with seed 8471291, skipping every 524th row (the earlier pilot) and every row in three-way.csv. It split them 100,000 train, 50,000 validation, 100,000 test.
2. `start_scan.cpp` ran all 50 starts (25 roots × 2 orders) on every tree at 4,096 calls, verified each labeling, and stored the calls and 12 features per vertex. Root 0 keeps the canonical sibling symmetry. Other roots collapse sibling leaves only.
3. `start_fit.py` fit the two decision trees on train only. `start_schedule.py` built one greedy list per cap (48, 64, 96, 128, 192, 256, 512) on train only, choosing the start with the most new solves per call. It charged 20 calls for each reroot.
4. `start_bench.cpp` ran all 12 modes on validation. The cap-256 list (mode 10) used the least CPU, narrowly ahead of cap 192 (0.634 against 0.646). Only modes 0 to 4 and 10 then ran on test, once.

## Limits

- Ordinary graceful only. Whether the same complementary-start effect holds for the odd-graceful and SEM searches is untested, and those searches use different proposal rules.
- The schedule depends on the preorder numbering of the canonical encoding. It will not transfer to other vertex numberings or orders without rescanning.
- Timings exclude reading, writing and verification outside the search and vary with machine load. Calls and solve rates reproduce exactly.

## Reproduction

Run in an empty directory with REPO and MATCHED set to absolute paths, and three-way.csv from ~/graceful25.

```bash
set -eo pipefail
export OMP_NUM_THREADS=28
python3 "$REPO/analysis/start_sample.py" "$MATCHED" three-way.csv
g++ -O3 -march=native -std=c++17 -fopenmp -I"$REPO/analysis" "$REPO/analysis/start_scan.cpp" -o scan
for s in train validation test; do ./scan < $s.keys > $s.scan; done
python3 "$REPO/analysis/start_fit.py" > fit.txt
python3 "$REPO/analysis/start_schedule.py"
g++ -O3 -march=native -std=c++17 -fopenmp -I. -I"$REPO/analysis" "$REPO/analysis/start_bench.cpp" -o bench
./bench 0 1 2 3 4 5 6 7 8 9 10 11 < validation.keys > validation.csv
./bench 0 1 2 3 4 10 < test.keys > test.csv
python3 "$REPO/analysis/start_report.py" validation.csv test.csv
```

The local copy of these outputs is ~/graceful25/starts.
