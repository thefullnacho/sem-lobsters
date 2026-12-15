# The order-26 leftovers: where the three problems part ways

The alpha route left 93,030 of the 279,793,450 order-26 trees unlabeled. They are not random. They are short, bushy lobsters with a large leaf fan near the centre. In a random sample of the ones still open after a longer search, 52.8% provably have no alpha-labeling. At order 25 the same kind of leftover is hard for graceful and SEM search but easy for odd-graceful, as the [label rules](alpha-route.md#why-the-three-problems-meet-at-alpha) predict.

## Splitting hard alpha-trees from non-alpha trees

1. **A longer alpha pass** (alpha_edge, 5,000 nodes, order 1, 400 restarts, about 2 million nodes per tree) labeled 17,039 more, all passing the independent checker. That left 75,991 after 685 s wall.
2. **Brinkmann's exact search** ran on a random 1,500 of those (seed 26), capped at 20 s each.

| Exact result on 1,500 sampled trees | Trees | Share | Median time |
|---|---:|---:|---:|
| Alpha-deficit 1 (no alpha-labeling) | 790 | 52.7% | 0.27 s |
| Alpha-deficit 2 | 2 | 0.1% | 10.5 s |
| Has an alpha-labeling the solver missed | 255 | 17.0% | 1.02 s |
| Unresolved in 20 s | 453 | 30.2% | |

Scaled to all 75,991, at least about 40,000 order-26 trees are not alpha-trees. That is roughly 1 in 7,000. Deficit 2 is rare but present.

Brinkmann found 50 of the 255 missed alpha-labelings in under 0.1 s. So alpha_edge has a blind spot on some shapes, not just a budget limit. That is the next solver fix.

## Diameter 4 is a check against known theory

Every diameter-4 tree that is not a caterpillar has no alpha-labeling (Huang, Kotzig and Rosa 1982, see [first-look](first-look.md)). Counting partitions gives exactly 1,801 such trees on 26 vertices. The leftovers contain all 1,801 and no diameter-4 caterpillar. No caterpillar appears among the leftovers at any diameter, consistent with every caterpillar having an alpha-labeling.

## Shape

The comparison background is the every-280th sample of all order-26 trees, so each count scales by 280.

| Feature | Leftover rate |
|---|---|
| Diameter 4, 5, 6, 8, 10 | 92%, 15%, 2.9%, 0.13%, 0.017% |
| Leaves 12, 16, 19, 22 | 0.018%, 0.13%, 1.4%, 22% |
| Degree of a centre vertex 3, 7, 11, 15 | 0.015%, 0.24%, 2.3%, 11% |
| Lobster / other / caterpillar | 0.073% / 0.015% / 0 |

Among the exactly classified sample, compared by mean:

| Mean | Hard alpha-trees | Non-alpha trees |
|---|---:|---:|
| Diameter | 8.18 | 6.65 |
| Leaves | 13.4 | 15.9 |
| Largest leaf fan | 3.24 | 5.02 |
| Centre degree | 4.99 | 6.38 |
| Smaller colour class | 10.96 | 10.04 |
| Lobsters | 46.7% | 74.6% |

Non-alpha trees are short with a heavy hub and lopsided colour classes. These are the two-hub lobsters this repository started with. The hard alpha-trees are longer and more spread out, with even diameters (8 most often). [leftover_profile.py](../analysis/leftover_profile.py) computes the features.

## Order 25: how the native searches did on these trees

Each of the 52,174 order-25 leftovers was matched to its row in the paired inventory through its canonical code (tree_cert on the saved odd-graceful labeling). All matched and all were distinct.

| Native search | Leftovers | Other 104.6M trees |
|---|---:|---:|
| Graceful ascending: needed the reroot stage | 14.7% | 1.3% |
| Graceful ascending: at least 10,000 calls | 1.08% | 0.062% |
| Graceful descending: at least 10,000 calls | 3.44% | 0.32% |
| SEM: reached the dedicated retry stage (s3) | 4.04% | 0.23% |
| SEM: median recorded nodes | 892,174 | 386,244 |
| Odd-graceful: at least 100,000 nodes | 0.24% | 0.95% |
| Odd-graceful: median nodes | 27 | 26 |

Graceful and SEM require every vertex label to be distinct across the whole tree, so without alpha structure they struggle: roughly 11 to 17 times the hard-case rate. Odd-graceful only needs distinct labels within each colour class, and on these trees it is if anything easier than average. The 52,174 mix hard alpha-trees with non-alpha trees, since the order-25 leftovers were not split exactly.

Earlier, the 104 trees hard for all three searches were almost all alpha-trees ([alpha route](alpha-route.md)). Joint difficulty and missing alpha structure are different sets: one comes from search methods, the other from the tree.

## The blind spot was search order

Brinkmann's program is the same kind of search as alpha_edge: pick an edge value, try label pairs, label free endpoints. On 12 of the 50 trees it solved in under 0.1 s, a counting copy of it took 40,000 to 990,000 calls. alpha_edge took millions of nodes. Three differences in order closed the gap. With all three (`--style 63`) the node counts match Brinkmann's closely, for example 40,608 against 40,148, 88,713 against 88,599 and 346,387 against 345,960.

1. **Free edges scanned lowest degree first**, so leaf edges come before hub edges, with ties broken by breadth-first order from vertex 0.
2. **Label pairs tried middle-out**, and values taken in the order 1, m, 2, m − 1, ….
3. **The same symmetry half.** Reversing labels inside each class maps alpha-labelings to alpha-labelings and swaps the vertices holding 0 and λ. Brinkmann keeps the labelings where the 0-vertex has the larger index. Keeping the other half, equally valid, cost about 5 times as many nodes on these trees.

The new order does not replace the old stages. As stage 2 on the 307 order-25 held-out leftovers it solved 191 to 218, against 243 for the original stage 2. These trees need depth, and short restarts cannot reach it. As a single long attempt on trees the earlier stages missed, it adds to them:

- **Order-25 held-out:** it labeled 7 (5M nodes) or 16 (50M nodes) of the 22 alpha-trees left by stage 2.
- **Order-26 missed alpha-trees:** it labeled 184 of the 255 at 50M nodes, against 106 for the original order.
- **No false labelings:** it labeled none of the proven non-alpha trees in either test, as expected, since every labeling is verified before acceptance.

As stage 3 (5M nodes, one attempt) over all 75,991 still-open order-26 trees it labeled 3,840 more, all passing the independent checker, in 1,086 s wall. That leaves 72,151 open.

alpha_edge also now schedules trees one at a time across threads. With chunks of 64, a small, expensive input ran on one core. Results are unchanged.

## Longer exact run on the unresolved 453

The 453 sampled trees Brinkmann could not decide in 20 s were rerun with a 300 s cap.

| 300 s result | Trees |
|---|---:|
| Has an alpha-labeling | 73 |
| Deficit 1 | 181 |
| Deficit 2 | 5 |
| Still unresolved | 194 |

Across the whole 1,500-tree sample that makes 978 non-alpha (65.2%, seven at deficit 2), 328 alpha (21.9%) and 194 unresolved (12.9%). Scaled to the 75,991 trees that sample came from, about 49,500 order-26 trees have no alpha-labeling, roughly 1 in 5,650 of all order-26 trees.

## Are the unresolved ones the two-hub family?

Mostly not. Count hubs, vertices carrying three or more leaves:

| Group (20 s run) | No hub | One hub | Two hubs | Three or more |
|---|---:|---:|---:|---:|
| Hard alpha-trees | 27.5% | 32.5% | 29.0% | 11.0% |
| Non-alpha | 9.0% | 23.9% | 31.8% | 35.3% |
| Unresolved | 51.0% | 36.0% | 11.5% | 1.5% |

Proven non-alpha trees are mostly two-hub or many-hub trees, the shapes this repository's alpha-deficit results address. The trees exact search cannot settle are different. They have one high-degree vertex carrying many pendant 2-paths (a degree-2 vertex ending in a leaf), like a spider with legs of length 2.

| Mean after the 300 s run | Pendant 2-paths | At the top hub | Top degree | Hubs |
|---|---:|---:|---:|---:|
| Alpha | 6.07 | 4.19 | 8.23 | 0.71 |
| Deficit 1 | 5.37 | 3.93 | 8.37 | 0.87 |
| Deficit 2 | 2.20 | 2.00 | 9.20 | 2.00 |
| Unresolved | 7.32 | 5.92 | 8.68 | 0.36 |

The more length-2 legs at the top hub, the harder exact alpha search becomes. Whether these trees are alpha-trees is open here. A family study like the two-hub landscape fits it: a hub with k legs of length 2 plus small attachments, exact at small orders.

## Files

In ~/graceful25/alpha/full26: c3.bin (17,039 extra alpha certificates), c4.bin (3,840 from stage 3), left4.txt (72,151 still open), exact_sample.out (outcome, seconds, tree for the 1,500) and t453.out (the 300 s rerun). The blind-spot test sets are in ~/graceful25/alpha/blind. Profiles are in ~/graceful25/alpha/profile26. The order-25 row indices are in ~/graceful25/alpha/full25/left_rows.npy.
