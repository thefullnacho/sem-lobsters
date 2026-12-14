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

Every diameter-4 tree that is not a caterpillar has no alpha-labeling (Stefanec 2009, see [first-look](first-look.md)). Counting partitions gives exactly 1,801 such trees on 26 vertices. The leftovers contain all 1,801 and no diameter-4 caterpillar. No caterpillar appears among the leftovers at any diameter, consistent with every caterpillar having an alpha-labeling.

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

## Files

In ~/graceful25/alpha/full26: c3.bin (17,039 extra alpha certificates), left3.txt (75,991 still open), exact_sample.out (outcome, seconds, tree for the 1,500). Profiles are in ~/graceful25/alpha/profile26. The order-25 row indices are in ~/graceful25/alpha/full25/left_rows.npy.
