# When to try the interior solver on 25-vertex trees

Try the interior solver first on trees with **at least 10 leaves**. Give it up to 65,536 draws. Send every skip and miss to the existing pipeline. This rule is experimental and specific to order 25.

## Held-out replay

| Initial search on the same 100,000 trees | CPU seconds | Unresolved |
|---|---:|---:|
| Alpha then direct | 7,613.819 | 278 |
| Interior solver when eligible, then alpha and direct on remaining trees | 1,258.220 | 0 |

CPU time fell by **83.47%**. All 400 blocks of 250 trees used less CPU. The separate paired estimate was 1,262.413 seconds. [Full results by interior size](sem-routing-runs.txt) include both training runs and the test. The missed_after column uses the paired estimate. The replay line gives the actual final split.

Of 87,680 eligible trees, 73,614 were solved by the interior solver, including all 278 baseline misses. The standalone binary reproduced the same hit flags and draw counts. The independent tree_cert checker verified every interior hit. The remaining 26,386 trees included 12,320 skips and 14,066 exhausted draw budgets. Alpha solved 1,345 and direct solved 25,041. The Python harness checked all successful labels and edge sums.

Counting leaves is sufficient to make this routing decision. With exactly ten leaves the solver succeeded on 4,749 of 14,347 trees, saving about 45 CPU seconds in the paired comparison even after charging every failed draw. With eleven leaves it succeeded on 15,383 of 19,244. Keep the fallback for other samples. No production worker settings changed.

## Choosing the rule

The two random samples came from distinct row positions in the verified 104,636,890-tree SEM archive. We sampled without replacement with Python seed 20261213, removed all labels and costs, and used 100,000 trees for training and 100,000 for testing. No restriction to retries or particular shapes was applied. Some trees from the historical retry study can occur in either sample.

On training data, a budget of 16,384 draws on every tree solved 60,062. Grouping trees by the number of vertices of degree at least two showed where the added cost outweighed the saved searches.

| Interior vertices | Hits / trees at 16,384 draws | CPU seconds used | Baseline CPU seconds avoided |
|---|---:|---:|---:|
| 13 | 16,579 / 19,840 | 14.17 | 871.99 |
| 14 | 8,295 / 19,338 | 29.13 | 302.33 |
| 15 | 1,559 / 14,475 | 30.34 | 44.93 |
| 16 | 108 / 7,981 | 19.50 | 3.33 |

Allowing 65,536 draws for at most 15 interior vertices solved 73,476 training trees. The estimated CPU saving increased from 75.64% to 83.58%. We fixed this rule before scoring the test data. It is the better of two configurations tested, with no claim of optimality.

## What the clocks measure

The baseline runs the worker's alpha stage (300 nodes, 200 attempts) and direct SEM stage on alpha misses (300 nodes, 100,000 attempts). Seeds are block index plus 1 and plus 100001 respectively in zero-based blocks of 250. Core seed 1 restarts per tree. Inputs retain the archived vertex numbering and edge order.

CPU times use the process CPU clock per row, summed across workers. The core measurement includes parsing, classification, misses and writing the row to the output stream. The baseline includes parsing and search up to the result, excluding output formatting. Neither includes external checks, interprocess transfer, startup, enumeration, archive work, or later caterpillar, deep and retry stages. Counts of misses are at this boundary. They do not indicate impossibility.

The paired estimate adds the core cost to the original baseline costs of trees still needing work. The test replay actually reruns the two stages on those trees in their original blocks, allowing for a different random sequence when earlier rows are skipped. Process CPU varies with scheduling, cache contention and hardware. The split and success counts are more reproducible than the timings.

## Running the rule

From the repository root, the third argument is the maximum number of interior vertices. Omit it to preserve the original behavior. A blank label field means the caller must fall back. A zero draw count distinguishes skips from failed attempts.

```bash
mkdir -p bin
g++ -O3 -std=c++17 analysis/sem_core.cpp -o bin/sem_core
bin/sem_core 1 65536 15 < trees.txt > first.txt
awk -F';' '$3=="" {print $1 ";" $2}' first.txt > remaining.txt
```

## Reproduction

Use an empty scratch directory. Set REPO to this repository, SEM to the order-25 .xz archive and WORKER to the directory containing alpha_sem.c and sem_direct.c from the original worker. The two worker sources are external to this repository. The scripts compile instrumented copies in temporary directories. They require Linux, g++, gcc and Python 3.10 or newer.

```bash
set -eo pipefail
xz -dc "$SEM" | python3 "$REPO/analysis/sample_routes.py"
python3 "$REPO/analysis/route_baseline.py" "$WORKER" train
python3 "$REPO/analysis/route_time.py" train 25 16384
python3 "$REPO/analysis/route_time.py" train 15 65536
python3 "$REPO/analysis/route_report.py" train 25 16384
python3 "$REPO/analysis/route_report.py" train 15 65536
python3 "$REPO/analysis/route_baseline.py" "$WORKER" test
python3 "$REPO/analysis/route_time.py" test 15 65536
python3 "$REPO/analysis/route_baseline.py" "$WORKER" test 8 test.15.65536.cpu
python3 "$REPO/analysis/route_report.py" test 15 65536
```
