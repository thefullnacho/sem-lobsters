# Ordinary graceful labels at order 25

Every one of the 104,636,890 keys in the [paired inventory](../certificate-comparison.md) has a verified graceful labeling under each of two traversal orders. This is a new local dataset for paired comparisons, not a new order record. [Fang (2010), sections 2 and 3](https://arxiv.org/html/1003.3045v2) describes a related descending-difference algorithm and reports verification through 35 vertices.

## What was measured

The solver reads only the tree key from each inventory row. It numbers vertices in preorder from the centre, starts with label zero at the root, and places differences 24 down to 1 on edges from the labeled frontier. Equal sibling branches are exposed one at a time. A call includes terminal success and failed branches. The recorded total includes all restarts. The restricted search can miss solutions.

A pilot used every 524th inventory row from row zero. Both modes solved all 199,689. Mode 1 visits eligible vertices in ascending preorder index, averaging 344.1 calls on the pilot. Mode 0 tries descending order, averaging 582.0. The full comparison therefore includes the pilot trees used to choose the main mode.

The initial cap is 4,096 calls. Both modes then try the same 25 root choices in order (7j+1) mod 25 for j from 0 to 24, with 8,192 calls each, descending order and sibling leaf symmetry only. The final fallback uses up to 256 randomized trials capped at 32,768 calls each, seeded by the key. Its order is reproducible. Fang used a different fallback and budget. The stage counts cannot be compared as a speed benchmark.

| Traversal | Initial success | Reroot stage | Random stage | Missing |
|---|---:|---:|---:|---:|
| Ascending | 103,223,037 | 1,413,852 | 1 | 0 |
| Descending | 102,433,251 | 2,203,623 | 16 | 0 |

The independent checker reconstructs parent labels directly from a stack, verifies distinct labels 0 through 24 and the difference set 1 through 24, checks root and stage metadata, and compares every key against the strictly ordered paired inventory. It does not independently regenerate the unlabeled trees. A Python pass also checked both pilot outputs. The final build reproduced the main pilot labels and counters exactly, excluding CPU timing.

## Where the searches overlap

The exploratory cutoffs are 10,000 cumulative graceful calls, 100,000 recorded odd-graceful nodes and SEM passing beyond the initial alpha and direct searches. The last category includes caterpillar constructions. Those older counters can omit earlier attempts. The three measures are not interchangeable.

| Graceful traversal | Above graceful cutoff | Also odd | Also SEM | All three | Expected all three within leaf counts |
|---|---:|---:|---:|---:|---:|
| Ascending | 65,222 | 1,088 | 2,525 | 22 | 10.71 |
| Descending | 338,589 | 3,759 | 10,622 | 91 | 54.16 |

The expectation preserves the actual odd-and-SEM overlap in each leaf class, multiplying that count by the graceful threshold rate in the same class and summing. The observed overlap is sensitive to traversal. A total of 104 shapes crossed all three thresholds in either run, with nine in both. Of those nine, two took the SEM caterpillar construction.

Testing the nine from every starting vertex in both directions gave 308 successes in 450 attempts at 4,096 calls each. Each tree had a start and order that solved it in 25 to 44 calls. The probe uses leaf-only symmetry throughout. These are selected cases, and finding the best start after the fact does not give a rule for choosing one in advance. Both original runs shared the reroot schedule.

[Full threshold report](comparison.txt), [ascending counts](cross.csv), [descending counts](reverse.csv). Bands 0 through 3 split the cumulative calls at 1,000, 10,000 and 100,000. The columns first and random count trees solved at those stages.

## Exact counts on a smaller family

[The 17-vertex example](../graceful-sources.md) extends to all four unequal nonempty end splits of nine leaves on a four-vertex spine. For each split, move one of the four middle leaves from 2+2 to 1+3 or 3+1. Four of eight moves changed the graceful and SEM counts in opposite directions. Both exact traversals agree. [Columns are the four leaf counts, graceful count and SEM count](moves.txt). Sibling swaps are collapsed. The large archive measures discovery effort, not the number of solutions.

## Data and reproduction

The local output directory is ~/graceful25. Each .bin search file has 104,636,890 fixed 64-byte rows in the same order as matched.bin. Read with the NumPy dtype in analysis/graceful_compare.py. In little-endian order the fields are uint64 key, cumulative calls and thread CPU nanoseconds, uint32 first-attempt calls and number of attempts, 25 one-byte labels, one-byte successful root and stage (1 initial, 2 reroot, 3 random, 0 unresolved), then five padding bytes. The 50-bit key opens each vertex with a 1 and closes it with a 0. Label indices are opening order. The local SHA256SUMS records both runs and the paired input. CPU times differ on reruns.

Use a fresh output directory. Set REPO and MATCHED to absolute paths. The two search archives use about 13.4 GB together. No live worker is required.

```bash
set -eo pipefail
export OMP_NUM_THREADS=28
g++ -O3 -march=native -std=c++17 -fopenmp "$REPO/analysis/graceful25.cpp" -o search
g++ -O3 -std=c++17 -fopenmp "$REPO/analysis/check_graceful25.cpp" -o verify
g++ -O3 -std=c++17 "$REPO/analysis/graceful_roots.cpp" -o probe
./search 1 < "$MATCHED" > graceful.bin
./search 0 < "$MATCHED" > reverse.bin
./verify "$MATCHED" < graceful.bin > cross.csv
./verify "$MATCHED" < reverse.bin > reverse.csv
python3 "$REPO/analysis/graceful_compare.py" "$MATCHED" > comparison.txt
awk -F, 'NR>1 && $4>=10000 && $5>=10000 {print $2}' three-way.csv | ./probe > root.csv
node "$REPO/analysis/spine_counts.js" --moves > moves.txt
```

The local three-way.csv contains the union of the two selections, with zero-based row indices, decimal keys, edge lists, primary labels and effort counters. outliers.csv contains primary graceful runs reaching 100,000 calls. root.csv contains the 450 probe results. Keep integer keys as text when importing into spreadsheets.
