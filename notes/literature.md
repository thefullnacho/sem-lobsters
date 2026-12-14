# Literature check (2026-12-14)

What is already known about the results in notes/alpha26.md, notes/spiders.md and the order-26 runs. Sources read in full: Brinkmann, Crevals, Mélot, Rylands, Steffen, "α-Labelings and the Structure of Trees with Nonzero α-Deficit", DMTCS 14(1) (2012) 159-174, https://dmtcs.episciences.org/569, and Gallian, "A Dynamic Survey of Graph Labeling", Electron. J. Combin. DS6, twenty-ninth edition, 6 November 2026, https://www.combinatorics.org/ojs/index.php/eljc/article/view/DS6. Plus arXiv abstracts and searches. This is not exhaustive: the survey can lag preprints and conference talks.

## Alpha-labelings at order 26: already known, now reproduced

Brinkmann et al. computed the alpha-deficit of every tree with up to 26 vertices, and Appendix A of their paper tabulates the trees with nonzero deficit by deficit and maximum degree. Their order-26 table sums to **58,241**, exactly our count. It also matches in every maximum-degree column:

| Max degree | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Paper and ours | 514 | 5,100 | 12,485 | 14,701 | 11,037 | 6,519 | 3,648 | 1,968 | 1,083 | 575 | 309 | 151 | 84 | 37 | 19 | 7 | 3 | 1 |

By deficit, their order-26 numbers are 57,125 at deficit 1, 1,072 at 2, 42 at 3 and 2 at 4. We did not compute deficits.

So the count is not new. The match is still useful: two unrelated methods agree on every tree class. Theirs is a branch-and-bound edge search (plus a slower second program checked to 19 vertices). Ours is the capped edge-first heuristic, Brinkmann-order stage, and SAT. That validates the SAT encoding's UNSAT answers far beyond the 1,233-tree spot check.

Speed, roughly (different hardware, 14 years apart): they report 18.5 trees per second at 25 vertices on one 2.4 GHz Xeon core, so about 1,570 core-hours for order 25. Our order 25 took about 14 minutes wall for all three labelings. Our order 26 took about 39 minutes wall plus 83 CPU-hours of SAT for the last 72,151.

**The frontier.** No computation of alpha-labelings for all trees past 26 vertices turned up. Theirs extends only for bounded maximum degree: degree 3 to 36 vertices, 4 to 32, 5 to 31. A complete order-27 run (751,065,460 trees, A000055) would be new data. It would also test their questions directly, for example whether trees with maximum degree 5 and deficit 2 exist past 26 vertices (their Question 6.2.2).

## Spiders: the core facts are known

- **Comets.** Rosa and Širáň (1995, J. Graph Theory 19, 201-205), restated as Theorem 3.1 in Brinkmann et al.: the m-comet, a center with m pendant 2-paths, has alpha-deficit floor(m/3). That is our pure-spider deficit table, so the "floor(k/3)" pattern in notes/spiders.md is that theorem, not a new conjecture.
- **Three legs.** Huang, Kotzig and Rosa (1982, Util. Math. 21c) showed the spider with three legs of length 2 is graceful but has no alpha-labeling, per a search summary. Not read in the original.
- **Smallest deficit-d trees.** Brinkmann et al. Conjecture 6.1.1: the smallest trees with alpha-deficit k are the 3k-comets.
- **Extra leaves.** Their Theorem 1.2: for n >= k^2 + k, the number of n-vertex trees with deficit d and maximum degree n - k does not depend on n. That is about adding leaves at the hub, as in our S(k, l, 0) rows, but it is not the same statement.

Not found stated in the sources read:

- Our claim that a hub with k >= 3 pendant 2-paths plus any pendant leaves has no alpha-labeling. It extends the comet and three-leg facts with the same forcing argument, so it may be folklore.
- The tail threshold, where alpha returns at path-tail length 3, 5, 9, 15 for k = 2..5, and its parity exceptions.

Recent spider papers are about graceful labelings, not alpha: Shan and Zhong (arXiv:2605.14295), Dumitru and Nacu (arXiv:2607.12597).

## Verification records for the three conjectures

| Conjecture | Largest order verified in the survey | This project |
|---|---|---|
| Graceful (Ringel-Kotzig-Rosa) | 35, Fang 2010 | 25 and the alpha share of 26, below the record |
| Odd-graceful (Gnanajothi) | 12, Barrientos (Gnanajothi 10) | 13 to 25 verified (STATUS, certificate comparison), 26 now |
| SEM (Enomoto, Lladó, Nakamigawa, Ringel) | 17, Lee and Shan 2002 | 18 to 25 (Zenodo 23918678), 26 now |

Gallian quotes: odd-graceful, "She conjectures that all trees are odd-graceful and proves the conjecture for all trees with order up to 10. Barrientos [515] has extended this to trees of order up to 12." SEM, "Lee and Shan [2198] have verified this conjecture for trees with up to 17 vertices with a computer."

If the survey is current, the odd-graceful and SEM verifications here go far past the published records. The odd-graceful dossier in notes/odd-graceful-docs.zip reached the same reading earlier. This is the part worth writing up and archiving. Before any claim: search for preprints and theses since 2020 not yet in the survey, and keep the certificates and checker public with the claim.

Gallian also lists claimed proofs of the graceful tree conjecture by Gnang (arXiv:1811.07614, arXiv:2202.03178) without noting acceptance. The verification record cited is still Fang's 35.

## Implications used here

- alpha => odd-graceful: Gnanajothi (the survey: "every graph with an α-labeling has an odd-graceful labeling").
- alpha => SEM for trees: the survey's sentence "They prove that every tree with an α-labeling is super edge-magic" follows a citation of Yuansheng, Yue, Xirong and Xinhong (unpublished). The attribution is ambiguous. The construction in notes/alpha-route.md is checked directly on every labeling either way.

## What changes in the notes

- notes/alpha26.md: the 58,241 is a reproduction of Brinkmann et al. (2012), now with certificates and a SAT decision per tree.
- notes/spiders.md: the pure-spider deficit is the Rosa-Širáň comet theorem. The leaves claim and the tail threshold remain unconfirmed as new.
