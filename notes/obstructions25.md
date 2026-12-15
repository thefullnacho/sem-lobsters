# How much of non-α does a proved obstruction explain? (order 25)

Order 25 is fully decided: 36,903 non-α trees (~/graceful25/alpha/full25/non25.txt). [obstruction_cover.py](../analysis/obstruction_cover.py) applies the two cheap obstructions that need no search:

- **Parity**: Brinkmann et al. 2012, Cor. 4.2 ([sat-timeouts27.md](sat-timeouts27.md)).
- **Diameter 4, not a caterpillar**: Huang, Kotzig and Rosa 1982. This contains the spider lemma of [spiders.md](spiders.md) and the Rosa–Širáň comets.

| | trees | share of non-α | share of SAT time on non-α (150,105 s) |
|---|---:|---:|---:|
| parity | 274 | 0.7% | 43.8% |
| diameter 4 non-caterpillar | 1,430 | 3.9% | 0.2% |
| either (disjoint) | 1,684 | 4.6% | 43.9% |
| unexplained | 35,219 | 95.4% | 56.1% |

Checks: 1,430 is exactly the number of diameter-4 non-caterpillars on 25 vertices (partition count), so all of them are in the non-α set. Neither test fires on any of the 15,271 hard α-trees that SAT labeled. The two parity implementations agree on every tree.

## Are the unexplained trees spiders?

No. The table compares the residue with the 15,271 hard α-trees, which are the ones search missed and SAT labeled. That is the comparison that matters for routing.

| most 2-edge legs at a vertex | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8+ |
|---|---|---|---|---|---|---|---|---|---|
| unexplained non-α | 7.0% | 35.8% | 14.6% | 11.3% | 10.5% | 9.9% | 7.2% | 2.9% | 0.7% |
| hard α | 3.3% | 33.4% | 16.5% | 13.0% | 13.2% | 12.1% | 7.0% | 1.5% | 0 |

Up to 7 legs the two distributions are nearly the same. Legs separate them only at 8 or more (262 trees, all non-α). The spider is the extreme case, not the typical one.

Diameter separates them better:

| diameter | 5 | 6 | 7 | 8 | 9 | 10 | 11+ |
|---|---|---|---|---|---|---|---|
| unexplained non-α | 12.2% | 36.4% | 18.3% | 22.6% | 4.6% | 4.5% | 1.3% |
| hard α | 0.7% | 19.6% | 13.8% | 35.4% | 11.1% | 14.8% | 4.7% |

Among hard trees at diameter 5, 4,290 are non-α and only 108 are α. A diameter-5 obstruction, the next step after the Huang–Kotzig–Rosa diameter 4, is the most promising target for the next cheap certificate. [first-look.md](first-look.md) already has diameter-5 non-α families and Brinkmann's Lemma 5.1 route.

## Reading

- Counted by trees, the known obstructions explain 4.6% of non-α. Counted by solver time, they explain 44%, because parity trees are the ones SAT struggles with.
- The idea that non-α means spider or parity is not supported. Most non-α trees have one or two legs and look like hard α-trees.
- A dispatcher that runs the certificates first is still worth having: it removes the most expensive SAT cases for free. The remaining 95% still need SAT or new theorems.
