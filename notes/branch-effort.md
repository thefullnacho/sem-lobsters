# Solver effort against identical branches

Question: does α search get stuck once a vertex carries many identical branches, the spider pattern? Feature `same` is the largest number of isomorphic branches with at least two vertices hanging off one vertex. Leaves are excluded, because a vertex with many leaves is a caterpillar trait and caterpillars always have α-labelings. `legs` counts only pendant 2-edge paths, and from 5 upward the two features almost coincide. Computed by [branch_effort.py](../analysis/branch_effort.py).

## Search: yes, a steep jump

This uses the order-26 sample, every 280th tree (999,263), run through the two pinned stages of [predictions27.md](geometry/predictions27.md) with the order-27 binary. That reproduces the original leftover counts of 3,428 and 326 exactly.

| same | trees | missed by stage 1 | left after stage 2 |
|---:|---:|---:|---:|
| 1 | 596,294 | 0.24% | 0.004% |
| 2 | 352,654 | 0.33% | 0.025% |
| 3 | 43,990 | 1.0% | 0.20% |
| 4 | 5,474 | 3.7% | 0.99% |
| 5 | 739 | 17% | 5.7% |
| 6 | 98 | 47% | 26% |
| 7 | 13 | 62% | 31% |

Each extra identical branch from 2 to 6 multiplies the stage-2 leftover rate by about 4 to 8.

The longer passes (stage 3, 20,000 nodes × 2,048 tries; stage 4, 5,000,000 nodes, style 63) on the stage-2 leftovers show the share still open:

| same | order 26: trees | after stages 3–4 | order 27: trees | after stages 3–4 |
|---:|---:|---:|---:|---:|
| 1–6 | 89,279 | 71–82% | 161,207 | 61–68% |
| 7 | 3,042 | 89% | 6,847 | 78% |
| 8 | 594 | 99.7% | 1,492 | 95% |
| 9–13 | 115 | 100% | 286 | 100% |

From 8 identical branches up, the longer passes solve almost nothing. Those trees are 1% of the stage-2 leftovers at order 27, so skipping them saves only a few minutes of the 7.8-hour stage 3.

## SAT: the reverse

SAT outcome and seconds per tree are taken from left.sat (order 25, all 52,174), left4.sat (order 26, all 72,151) and the first 29,103 of the 112,297 trees at order 27 (run still going; input is ordered by shape, so the order-27 rows are not a random sample).

| same | 26: UNSAT | 26: median s | 26: mean s | 27: UNSAT | 27: timeouts | 27: mean s |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 97% | 0.6 | 1.3 | 45% | 11.7% | 136 |
| 2 | 85% | 0.8 | 2.5 | 54% | 2.8% | 41 |
| 3 | 79% | 1.0 | 3.7 | 63% | 0.5% | 20 |
| 4 | 76% | 1.1 | 5.4 | 67% | 0.7% | 28 |
| 5 | 74% | 1.3 | 7.2 | 68% | 0.2% | 27 |
| 6 | 76% | 1.5 | 6.0 | 76% | 0.2% | 24 |
| 7 | 82% | 1.2 | 2.8 | 80% | 0 | 9.4 |
| 8 | 99.2% | 0.5 | 0.7 | 99.5% | 0 | 2.8 |
| 9+ | 100% | 0.1–0.2 | 0.2 | 100% | 0 | 0.6 |

Spider-like trees are SAT's easiest cases. They are almost all non-α, and SAT proves it in under a second. All 252 order-27 timeouts so far have `same` ≤ 6, and 126 of them have exactly 2.

## Reading

- The pattern is real for search. Effort and failure climb steeply with identical branches, and from 8 up, search beyond stage 2 is wasted.
- It is not the general bottleneck. SAT handles the spider family almost instantly, and the trees that now cost the most (order-27 timeouts) have few repeated branches. That is a different hard class, not yet characterized.
- Routing rule supported by this data: after stage 2, send trees with `same` ≥ 8 straight to SAT. The saving is small at these orders. The rule matters more if the share of high-`same` leftovers grows with order (1,778 at 27 against 709 at 26).

Data: ~/graceful25/branch-effort (all.tsv, the order-27 SAT snapshot, sample stage leftovers, SHA256SUMS), regenerable with

```sh
python3 -B analysis/branch_effort.py all.tsv s26=sample26/trees.txt s26l1=l1.txt s26l2=l2.txt \
  f26l2=full26/left.txt f26l3=full26/left3.txt f26l4=full26/left4.txt f26sat=full26/left4.sat \
  f25sat=full25/left.sat f27l2=full27/S_stage2.txt f27l3=full27/left3.txt f27l4=full27/left4.txt f27sat=full27/left4.sat
```
