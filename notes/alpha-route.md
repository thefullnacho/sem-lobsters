# One alpha search, three labelings

Hard trees are not hard because they lack an alpha-labeling. Of the 104 order-25 trees that crossed the hardness threshold in all three searches (graceful, odd-graceful, SEM), 103 have one. An alpha-labeling converts directly into all three labelings. Brinkmann's edge-first search found one for each of those 103 in at most 2.6 ms, and every derived labeling passed an independent check.

## Why the three problems meet at alpha

Split the tree into its two colour classes. All three problems ask that the edge values form one run of consecutive integers, each used once. They differ only in the rule for vertex labels:

- **Alpha:** vertex labels are 0..m, each once, and every edge runs from the lower class (labels 0..λ) to the upper class. Edge value is b − a, always positive.
- **Graceful:** the same labels, but an edge may run either way, so its value is |b − a|.
- **Odd-graceful:** the lower class takes even labels and the upper class odd ones, so labels need only be distinct within a class.
- **SEM:** mirror the lower class. With labels λ − a + 1 and b + 1, each edge sum is λ + 2 + (b − a), so the sums are consecutive exactly when the alpha differences are.

From an alpha-labeling f with lower class 0..λ:

| Target | Lower class vertex | Upper class vertex | Edge values |
|---|---|---|---|
| Graceful | f | f | 1..m |
| Odd-graceful | 2f | 2f − 1 | 1, 3, …, 2m − 1 |
| SEM | λ − f + 1 | f + 1 | λ + 3 … λ + m + 2 |

The old SEM worker's alpha stage used the SEM row of this map. Its quick randomized search (300 nodes × 200 attempts) missed alpha-labelings that a stronger search finds at once.

## The test

The hypothesis was fixed before running: the 104 triple-hard trees in ~/graceful25/three-way.csv would have positive alpha-deficit more often than random trees with the same leaf count and diameter. There were five controls per case, drawn with seed 20261214 from 3,000,000 random inventory rows.

| Group | Trees | Positive alpha-deficit |
|---|---:|---:|
| Hard for all three searches | 104 | 1 (1.0%) |
| Matched controls | 520 | 7 (1.3%) |

One-sided Fisher exact p = 0.77. The hypothesis fails. Shared difficulty comes from how the three searches work, not from missing alpha structure.

## Alpha search as a common solver

[alpha_route.py](../analysis/alpha_route.py) takes Brinkmann's labeling, derives all three labelings and checks each from scratch.

| Set | Trees | Alpha | All three derived and verified | Time per tree |
|---|---:|---:|---:|---|
| Triple-hard cases | 104 | 103 | 103 | median 0.37 ms, max 2.55 ms |
| Matched controls | 520 | 513 | 513 | median 0.30 ms, max 9.08 ms |
| November SEM retry trees (data/retry_labelled_n25.txt) | 23,458 | 22,819 | 22,819 | 3.5 ms mean, one process |
| Random inventory rows, seed 778 | 2,000 | 2,000 | (not derived) | 0.36 ms mean, max 17 ms |

Times are single thread and include process start, except the retry row, which ran as one batch. The retry set includes the tree that took 14,003,802,336 SEM nodes. It has an alpha-labeling found in milliseconds.

Limits:

- **Not faster for SEM alone.** The interior solver in [sem-core](sem-core.md) clears the same 23,458 retry trees in about 0.7 s, so per problem it wins. The alpha route's gain is one search for three certificates.
- **Non-alpha trees are expensive here.** To report deficit 1 or more the program must exhaust the deficit-0 search, and a 100,000-tree random batch was still running after 10 minutes. A production route needs a capped alpha attempt with fallback. Brinkmann's program has no cap.
- **The patched copy stays outside the repository.** It adds one line in main that prints the labels. It is not committed, because the permission covers only the 128-bit change.

## What the alpha search does differently

Every solver in this repository places vertices one at a time and checks edge values as they appear. Brinkmann's program does the opposite. It branches on edge values in order of fewest placements (m and 1, then m − 1 and 2, and so on) and assigns both endpoints at once. The extreme values have only one or two possible endpoint pairs, so the hardest constraints are settled first. The same edge-first order applies to graceful, odd-graceful and SEM directly.

## Reproduction

Set MATCHED to the paired inventory, THREE to ~/graceful25/three-way.csv and PRINT to the patched binary (multi_alphadeficit.c with the line below added after `alphadef= alpha_deficit();` in main, built with gcc -O3).

```c
{ int v; printf("%d;",alphadef); for (v=1; v<=graph[0][0]; v++) printf(v>1?",%d":"%d", alphadef?0:label[v]); printf("\n"); fflush(stdout); }
```

```bash
python3 analysis/alpha_hard.py "$MATCHED" "$THREE" bin/multi_alphadeficit > alpha_hard.csv
python3 analysis/alpha_route.py "$PRINT" < alpha_hard.csv > alpha_route.csv
```

Outputs are in ~/graceful25/alpha.
