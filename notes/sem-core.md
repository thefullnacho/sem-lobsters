# Searching the interior of leafy trees first

The four highest retry counts in data/retry_labelled_n25.txt were 14,003,802,336, 12,039,514,055, 11,006,408,963 and 10,928,875,236 SEM nodes. Their odd-graceful certificates occur in c104 at one-based lines 140272, 115949, 625752 and 137455 respectively. Replaying og_direct on the archived edge order reproduced all four labels and node counts. It fixed the first edge to 0 and 47 and took the largest available odd difference at each step in breadth-first order. Each run reached its first solution in 24 calls with no backtracking.

## Does the starting edge transfer?

The odd edge mapped to vertices 0 and 1 in all four SEM inputs. Their archived SEM endpoint sums were 28, 26, 29 and 20. In fresh SEM runs we tried rooting at alternating endpoints and visiting the other endpoint first, keeping randomized sums. The original sem_direct and this variant each solved 0/40 trials at 1,000 attempts per trial and a 2,000-node cap per attempt (seeds 1 through 10, fresh process per tree). Visiting the anchor first also changes neighbor order. These censored runs cannot rank the two methods, and leave other uses of odd labels open.

## A constraint that removes a guess

Let n be the order, q = n−1, W the first required sum, and f the vertex labels. Add every edge sum. Each vertex label occurs once per incident edge. Counting each label once first gives

    n(n+1)/2 + sum_v (degree(v)−1) f(v) = qW + q(q−1)/2
    qW = 2n−1 + sum_v (degree(v)−1) f(v).

Leaves have zero weight. The four trees have only 5, 6, 5 and 6 interior vertices. At order 25 a degree-two interior vertex has weight one, so once the other interior labels are fixed its label is forced modulo 24. Both 1 and 25 must be tried when available in the same residue class.

The solver samples distinct labels for all but one interior vertex, then tries all free pivot labels that give an integral W. It rejects impossible or repeated interior sums. For the leaves it tracks unused labels, unused sums and remaining leaf counts per parent. A label or sum with one possible parent forces a placement. Otherwise it branches on the smallest free label. A parent's leaves are interchangeable, so it never explores their permutations. Exhausting the draw limit means unresolved. The solver uses no archived labels or odd certificates.

## Results and scope

Each of seeds 1 through 10 solved all 301, 1,012 and 23,458 retry trees at orders 23, 24 and 25 respectively. The benchmark independently checked every returned tree, permutation and set of sums. The cap was 250,000 core draws per input. See [all runs](sem-core-runs.txt). The same seed restarts on each tree, so trials across trees need not be independent.

One single-process order-25 pass took 0.657 to 0.707 seconds including input and output, excluding Python verification and compilation. This measures the selected retry corpus on this host. Core draws and old recursion counts use different units. No full enumeration speedup or universal labeling claim follows. The production worker is unchanged.

## Reproduce from the repository root

```bash
g++ -O3 -std=c++17 -Wall -Wextra analysis/sem_core.cpp -o bin/sem_core
for n in 23 24 25; do python3 analysis/bench_sem_core.py bin/sem_core "$n"; done
```

The optional anchor experiment needs NetworkX, GCC, the original worker source and the final odd-graceful chunk. The local sem_direct.c had SHA-256 e370ede80bc3cf0b93e6f158d381340436fb3c336990f068053f17671e057fb5.

```bash
python3 analysis/compare_anchor.py "$SEM_DIRECT_C" "$C104_GZ"
```

## Historical timing for the order-25 retry set

The November 10 worker records give these local times (EST). The first start comes from the creation of retry/out_part_00.txt and out_part_15.txt immediately after n25.log reported the residue. The other boundaries come from finish25.log.

| Phase | Start | End | Elapsed |
|---|---|---|---|
| First retry, 21,987 solved | 06:40:06 | 09:40:33 | 3 h 00 min 27 s |
| Second retry and local checks, remaining 1,471 solved | 09:40:33 | 10:08:11 | 27 min 38 s |
| Merge and two full coverage checks | 10:08:11 | 12:16:59 | 2 h 08 min 48 s |

The dedicated retry interval was 3 h 28 min 05 s. It includes orchestration and local checks, excludes earlier attempts in mixed chunks and excludes final merge and coverage checks. The earlier per-tree wall time cannot be reconstructed from chunk totals. Compare with caution because the new solver timing excludes verification and uses a single process.
