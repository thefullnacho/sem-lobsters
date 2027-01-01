## 2026-12-13

Added explicit odd-graceful and super edge-magic constructions for T(a), a ≥ 2, in [the proof](notes/T_a_labelings.md). Checked vertex labels and edge values for a = 2 through 1000. The prior alpha-deficit result separates these properties on the whole family.

The broader two-hub classification remains open. Next, vary the four-leaf hub size and test when both constructions extend by adding leaves.

## 2026-12-13 independent check

Run `python3 analysis/check_t_a.py` to check the published seed table against a tree rooted at x. Both constructions passed for a = 2 through 1000, including the full super edge-magic edge permutation and constant total. Swapping x and B failed in both rows as expected. This covers the two constructions only. The alpha-deficit result uses the separate checks in first-look.md.

## 2026-12-13 odd-graceful comparison

The December 11 merge log reports 104,636,890 distinct order-25 trees passing. The separate audit covered six of 105 chunks. Full certificate verification is pending transfer.

Checked all 11 final c104 retry labelings directly. All passed. Nine have a degree sequence present among the 23,458 order-25 SEM leftovers, but none matched as trees. Compared canonical rooted encodings and cross-checked with NetworkX isomorphism. This small sample comes from one chunk and cannot establish how search costs correlate. Next, check the 105 chunk hashes and compare effort on matched trees across the full order.

## 2026-12-13 certificate intake

The final manifest lists all 105 order-25 chunks, c000 through c104. Certificate contents remain unchecked. [non-production] Waiting for transfer completion and a local copy with read access. Next, verify the received files against the final manifest before analysis.

## 2026-12-13 full certificate check

Transfer complete. Verified 167,878,159 odd-graceful records at orders 13 through 25. At order 25 all 104,636,890 SEM and odd-graceful tree codes matched one-to-one. [Comparison and reproduction](notes/certificate-comparison.md).

Next, replay the four largest SEM retries with fixed seeds and count all failed attempts before timing any change in edge order.

## 2026-12-13 SEM retry experiment

Replayed the four odd-graceful searches. The starting-edge test and original SEM search each solved 0/40 under the short budget. A new standalone solver using interior labels and interchangeable leaves solved all 24,771 retry trees in each of ten seeds. Python checked every output. [Method, results and limits](notes/sem-core.md).

Next, measure routing cost and hit rate on an unselected sample before changing the worker. No deployment changes.

Historical baseline from the November 10 logs: the two dedicated order-25 retry passes took 3 h 28 min 05 s. Earlier attempts in mixed chunks cannot be isolated. See the timing table in the SEM retry notes.

## 2026-12-13 order-25 routing benchmark

On 100,000 held-out trees, trying the interior solver for trees with at least 10 leaves (65,536 draws, seed 1) before alpha and direct reduced measured search CPU by 83.47%. The initial stages left zero unresolved versus 278 before. [Method and replay](notes/sem-routing.md). The live worker is unchanged.

Next, test end-to-end throughput on a separate worker chunk including generation, handoff, verification and compression before rollout.

## 2026-12-13 structural comparison

[Shape study](notes/shape-study.md) completed across the full matched order-25 archive, two 100,000-tree samples and 10,907 one-leaf moves. The two searches showed weak overall rank agreement but excess overlap in the difficult cases after grouping by structure. Moving from 2 + 2 to 3 + 1 leaves produced fewer sampled completions after collapsing sibling swaps even though named counts rose. No worker changes.

Next experiment, use the number of remaining labels available to each leaf parent to guide interior label choice, then test on fresh shapes and seeds.

## 2026-12-13 leaf concentration and guided proposals

[Experiment](notes/fan-study.md) covers 3,000 new pairs, a 12,000-tree pilot and 25,000 unrestricted confirmation trees. Parent shortages increased in all 15 groups. Guiding by unused sums and leaf room solved 74,781 of 75,000 confirmation trials. Direct search handled the eight shapes left after three seeds. The live worker is unchanged.

Next, benchmark guided proposals with archived worker edge order and full handoff costs. An ordinary graceful run could isolate the effect of the odd-difference constraint on the same trees.

## 2026-12-13 graceful literature and exact example

[Source notes and exact counts](notes/graceful-sources.md) distinguish Fang's search outcomes from Anick's solution counts. Two exact traversals agreed on three 17-vertex trees. The two asymmetric leaf moves give equal five-variable inputs but different graceful counts. No order-25 graceful dataset was imported.

Next, test whether adjacency of high-degree parents adds predictive value on a broader exact-count sample.

## 2026-12-13 ordinary graceful dataset

Generated and independently verified both ordinary graceful traversal orders for all 104,636,890 paired order-25 trees. [Results and format](notes/graceful25/README.md). Archives and per-tree extracts are local in ~/graceful25. The nine shared threshold cases all had a start solving them in at most 44 calls. The small exact-count study now covers 12 shapes.

Next, test a prespecified root selection rule on a separate sample before treating the best starts as a solver improvement. No worker or deployment changes.

## 2026-12-13 graceful start rules

On 100,000 held-out order-25 trees, a twelve-start list with 256 calls per start cut ordinary graceful search CPU by 35.1% and solved 99.98% before fallback, against 98.70%. It was chosen on training and validation splits before the test run. [Method and results](notes/start-rules.md). Single starts chosen per tree by learned features barely beat always rooting at a fixed leaf. Short capped tries from different roots fail on different trees, and the best start per tree would average 33.7 calls against 195.8, so most of the gain is still unclaimed. No worker changes.

The odd-graceful run bundle is now in notes/odd-graceful-docs.zip. Zenodo 23918678 (SEM certificates, orders 18 to 25) is this project's own earlier brute-force release.

Next, test whether the complementary-start effect carries over to the odd-graceful and SEM searches on the same trees.

## 2026-12-13 alpha route

[Alpha route](notes/alpha-route.md): 103 of the 104 trees that were hard for all three searches have an alpha-labeling (matched controls 513 of 520, p = 0.77), so the prespecified hypothesis that hardness comes from missing alpha structure failed. An alpha-labeling converts into graceful, odd-graceful and SEM labelings at once. Brinkmann's edge-first search found one in milliseconds for every alpha tree tested, including 22,819 of the 23,458 November SEM retry trees, and all derived labelings passed. Per problem it is slower than the tuned solvers, and non-alpha trees need a cap it lacks. No worker changes.

Next, write a capped edge-first search (extreme edge values first, both endpoints at once) in our own code. Use it as a single first stage that emits all three labelings, then measure the non-alpha residue and full-order throughput at order 25 before going to order 26.

## 2026-12-13 edge-first alpha solver

[alpha_edge.cpp](notes/alpha-edge.md) resolved 99,936 of 100,000 held-out order-25 trees in 13.5 CPU seconds (1.2 s wall), emitting verified graceful, odd-graceful and SEM labelings for each. Short capped restarts mattered most. Settings were fixed on training data first. Of the 64 left, at least 35 are not alpha-trees. Per problem the tuned solvers are still faster, but this is one search for all three. No worker changes.

Next, time the full pipeline at order 25: this solver first, then the existing per-problem solvers on the residue, including generation and I/O. Then decide whether order 26 runs through it.

## 2026-12-13 full order-25 run through the alpha route

[Pipeline](notes/alpha-pipeline.md): generated all 104,636,890 order-25 trees and produced verified graceful, odd-graceful and SEM labelings for every one in about 14 minutes wall. The alpha solver covered 99.95%, the existing solvers labeled the remaining 52,174, and an independent checker passed every alpha certificate. alpha_edge now runs at any order up to 31 and sem_core accepts order 26. An order-26 sample of 999,263 trees (every 280th) was fully labeled for odd-graceful and SEM, projecting a full order-26 run at roughly 45 to 50 minutes and 9.5 GB. Certificates are in ~/graceful25/alpha. No worker changes.

Next, run the full order 26 (new odd-graceful and SEM data). Graceful needs an order-26 fallback first if graceful is wanted there too.

## 2026-12-13 order 26

[Full run](notes/alpha-pipeline.md#order-26-full-run): all 279,793,450 order-26 trees have verified odd-graceful and SEM labelings, from about 39 minutes wall. The α route labeled 279,700,420 (99.967%) with all three labelings, and the independent checker passed every certificate. The fallback labeled the 93,030 leftovers for odd-graceful and SEM. Graceful for those leftovers is not done, because graceful25 is fixed to order 25. Certificates (9.5 GB) and checksums are in ~/graceful25/alpha/full26. No worker changes.

Next, check the literature for odd-graceful and SEM at order 26 before any claim. Decide on archiving (the Zenodo pattern used for SEM at 18 to 25). The 93,030 leftovers are the order-26 dataset where the three problems part ways.

## 2026-12-13 order-26 leftovers

[Leftover study](notes/leftovers26.md): a longer alpha pass labeled 17,039 of the 93,030 leftovers. An exact check on 1,500 of the remaining 75,991 found 52.8% non-alpha (2 at deficit 2), 17% alpha-trees the solver missed (50 found by Brinkmann in under 0.1 s, so a blind spot) and 30% unresolved in 20 s. That puts at least about 40,000 order-26 trees at no alpha-labeling. All 1,801 diameter-4 non-caterpillars are among the leftovers, matching theory. Non-alpha trees are short, bushy lobsters with a heavy hub. At order 25 the leftovers were 11 to 17 times as likely to be hard for graceful and SEM search, but no harder for odd-graceful.

Next, find and fix alpha_edge's blind spot using the 50 fast Brinkmann cases, then resolve the 453 timeouts with a longer exact run.

## 2026-12-13 alpha blind spot and the hardest leftovers

[Leftover study, updated](notes/leftovers26.md): the solver's blind spot was search order. `--style 63` reproduces Brinkmann's order (lowest-degree edges first, middle-out pairs, the same symmetry half) and matches his node counts. As a third stage it labeled 3,840 more order-26 trees, leaving 72,151 open. The 300 s exact rerun on the 453 settled 259 (73 alpha, 181 deficit 1, 5 deficit 2), leaving 194. Across the sample, about 49,500 order-26 trees are not alpha-trees. Proven non-alpha trees are mostly two-hub or many-hub. The undecidable ones are spiders with many length-2 legs on one hub, not the two-hub family.

Next, an exact family study of hubs with k legs of length 2 at small orders, then extend upward as in the two-hub landscape.

## 2026-12-14: length-2 spiders (notes/spiders.md)

The order-26 trees exact alpha search can't settle are mostly a hub with many pendant 2-paths. Proved: a hub with k >= 3 pendant 2-paths plus any pendant leaves has no alpha-labeling (forced extreme values). Exact deficits: 1 for k = 3..5, 2 for k = 6..8. A path tail at the hub buys alpha back only at length 3, 5, 9, 15 for k = 2..5 (conjecture k^2 - 3k + 5). So the unresolved 194 are most likely non-alpha at deficit 2, hard to prove by exhaustive search. Next: SAT/CP-SAT encoding to settle them (needs a solver installed), literature check.

## 2026-12-14: SAT decides alpha (analysis/alpha_sat.py)

A CaDiCaL encoding of alpha existence agrees with Brinkmann on 85 of 85 known cases and settles all 194 order-26 trees Brinkmann left open at 300 s: 32 alpha (labelings checked), 162 non-alpha, in about 7 minutes. The 1,500 sample is now fully decided: 76.0% of the leftovers are non-alpha, about 57,750 order-26 trees. Next: run SAT on all 72,151 open trees (hours on 30 cores); log DRAT proofs if UNSAT results are to be cited.

## 2026-12-14: order 26 fully decided for alpha (notes/alpha26.md)

SAT on the last 72,151 open trees (2 h 46 min, 30 workers): 13,910 alpha, 58,241 non-alpha, none undecided. Order 26 totals: 279,735,209 alpha, 58,241 non-alpha (1 in 4,804). Checks: SAT labelings re-verified, 1,233/1,233 agreement with Brinkmann, all 1,801 diameter-4 non-caterpillars UNSAT. Fixed: CaDiCaL ignored the time cap; alpha_sat.py now kills a child process at the cap. Before citing the non-alpha count: log DRAT proofs and check them, and do a literature check on known non-alpha counts.

## 2026-12-14 order-26 eight-leg family

[Full family check](notes/alpha26.md#eight-or-more-legs-across-the-full-order) found 719 distinct shapes. All 19 verified α witnesses have eight legs and a single additional branch. SAT reports UNSAT for the other 700. Next, prioritize independent proof checking for the 433 cases where at least two branches remain after eight legs are removed. No worker changes.

## 2026-12-14: literature check (notes/literature.md)

The order-26 non-alpha count 58,241 matches Brinkmann et al. (DMTCS 2012) exactly, in total and in every max-degree class: a reproduction, and an independent check of the SAT run. The comet deficit floor(m/3) is Rosa-Širáň (1995). Per Gallian's survey (29th ed., Nov 2026), odd-graceful is verified only to order 12 and SEM to 17, so this project's odd-graceful 13-26 and SEM 18-26 are the parts beyond published records. Graceful's record is 35 (Fang 2010). No all-trees alpha computation past order 26 found: order 27 would be new.

## 2026-12-14 population geometry by leaf moves

[Maps and checked example](notes/geometry/README.md) cover the initial leftovers at 25 and 26 and the 58,241 SAT negatives at 26. One component contains 58,065 negatives. Four shapes need five leaf moves to reach an α tree, the maximum under these classifications. SAT took longer near the boundary. The diameter-7 dip in counts disappears in population rates. Negative answers still depend on the existing SAT results.

Next, evaluate neighbor fractions available before SAT on a separate order for scheduling. No changes to workers or proof tooling.

## 2026-12-14 order-27 geometry freeze

[Four solver-leftover predictions](notes/geometry/predictions27.md) now specify the population, settings, definitions, miss criteria and scorer revision 1694053. Both baselines reproduced. The separate non-α forecasts and the order-27 launch remain with Claude. No production run started here.

## 2026-12-14 order-26 geometry sensitivity checks

[Subtraction results](notes/geometry/subtract26.md) show 23 of the 25 trees at least four moves from α have eight or more legs. The other two have eight and seven identical forks. Removing all 2,924 negatives with seven identical nontrivial branches leaves 55,317, all within three moves of α. The split at 7 to 8 persists. Next, test this exploratory pattern on an independent order. Frozen targets and running jobs unchanged.

## 2026-12-14: order-25 non-α set and frozen non-α predictions for 27
- SAT on the 52,174 order-25 leftovers: 15,271 SAT, 36,864 UNSAT, 39 timeouts. UNSAT + timeouts = 36,903 = Brinkmann et al. 2012, every max-degree column 4..21. 4 h rerun on the 39 in progress (~/graceful25/alpha/full25/t39.sat).
- First run hung at tree 4,127 (fork-in-thread deadlock on child exit); fixed in b34a306 and resumed.
- Frozen scorer reproduces the order-26 non-α row; order 25 non-α scored. Non-α order-27 forecasts frozen in notes/geometry/predictions27-nonalpha.md before any order-27 data.

## 2026-12-14 seven-branch replication

[Order-25 check](notes/geometry/repeat-check.md) found all 17 trees at least four moves from α have seven or more identical nontrivial branches. The same 17 survive excluding every timeout. A separate rooted-component counter reproduced all 25 cases at order 26. Next, compare after order 27 has complete classifications. Both frozen forecasts and live jobs were left alone.

## 2026-12-14 historical tree animation

[Interactive viewer, GIF and reproducible history](notes/geometry/history/README.md) cover orders 7–26. The observed maximum distance to α steps up every four orders, fitting floor((n − 3)/4) throughout the range. Each order has a shortest route with a checked endpoint. Cuts at 22–24 remain unscored. Targeted SAT neighborhoods established matching depth bounds there. Scratch files are in ~/graceful25/history.t4xfXA. Next, compare with the separately frozen order-27 results once available. No order-27 data used or changes to the live pipeline.

## 2026-12-14 gracious relaxation at orders 25–27

[Checked results and spider derivation](notes/gracious/README.md). All 264,976 tested shapes have independently checked gracious and odd-graceful witnesses, including all 169,832 two-stage misses at 27. The single six-move leftover is the 13-legged spider and its minimum inversion count is 22. Local certificates in ~/graceful25/gracious.UMcuxj. Next, compare with actual non-α depth after classification. Running jobs, solver and frozen predictions unchanged.

## 2026-12-14 gracious gap closed at 7–24
[notes/gracious/gap.md](notes/gracious/gap.md): every tree on 7–24 vertices has an independently checked gracious (so odd-graceful) labeling; with 25–27 this covers every tree up to 27 vertices (order 27 stages 1–2 uncertified). Published bound found: 20 edges (Grannell, Griggs, Holroyd, via Gallian). Witnesses in ~/graceful25/gracious-gap. Order-27 decide chain still running.
- 2026-12-14 20:24: 39 order-25 timeouts rerun at 4 h: 36 UNSAT, 3 still timed out, none SAT. Baseline stands (addendum in predictions27-nonalpha.md).

## 2026-12-14 inversion geometry
[Comparison, bounds and order-27 forecasts](notes/inversions/README.md). Audited 95,144 non-α trees at orders 25–26. Common-budget medians increase at every depth, but matching on three structural features largely removes the pairwise advantage. Five of six depth-five minima proved, three-edge tail still bounded by 1–13. Local run ~/graceful25/inv.OTiff8. Next score the frozen comparisons once the order-27 non-α set is complete. No change to the live search.

## 2026-12-14 exact inversion and α-deficit comparison
[Paired census](notes/inversions/deficit.md) covers 1,000 non-α trees through order 16. At equal order, 4,740 strict agreements, 23 ties and no reversals. A separate enumerator confirmed the two order-14 trees with minimum three inversions and different deficits. Five larger pilots timed out. Local files in ~/graceful25/deficit.Y2kaNC. Next test for reversals at order 17.

## 2026-12-14 inversion vs α-deficit at orders 17–19 (Astra's run, committed by Claude)
[notes/inversions/deficit.md](notes/inversions/deficit.md#orders-1719-the-ordering-breaks): Astra stalled with orders 17–19 computed but uncommitted. The first reversal is at order 18: hub + five 2-paths + a 6-leaf fork has deficit 1 but needs 5 inversions, while eleven deficit-2 trees need 3. Reversals: 0 at 17, 19 at 18, 68 at 19. All 4,075 witnesses were rechecked independently, the committed solver reproduces the data, and the enumerator confirms the order-18 pair. Two solver variants agree on every minimum (largest-first on all of 18–19, unpruned on all 110 trees with I ≥ 3). Files in ~/graceful25/higher.ayw02Q.
- 2026-12-15 04:04: order-27 longer search passes done. Stage 3 (7.8 h): 55,804 of 169,832 labeled. Stage 4 (30 min): 1,731 more. 112,297 trees went to SAT (900 s cap, 30 workers) at 04:03; files in ~/graceful25/alpha/full27.

## 2026-12-15 solver effort vs identical branches
[notes/branch-effort.md](notes/branch-effort.md): search failure climbs about 4–8× per extra identical branch at a vertex (order-26 sample, 0.004% to 31% left after stage 2), and from 8 identical branches up, stages 3–4 solve almost nothing. SAT is the reverse: spider-like trees are its easiest cases, under a second and nearly all UNSAT. All 252 order-27 SAT timeouts so far have at most 6 identical branches. Suggested routing: same ≥ 8 goes straight to SAT after stage 2 (small saving now). The next open question is what makes the low-branch SAT timeouts hard.

## 2026-12-15 SAT timeouts are mostly a parity obstruction (provisional)
[notes/sat-timeouts27.md](notes/sat-timeouts27.md): if the odd-degree vertices form exactly one colour class and the fixed α label blocks have the wrong parity, the tree has no α-labeling. This covers all 39 order-25 timeouts, including the 3 open after 4 h, so order 25 is fully decided. It also covers 230 of 273 order-27 timeouts so far, and 632 trees in all of order 27's SAT input. It cannot happen at even orders, which is why order 26 had no timeouts. Checked against all trees at orders 8–21. 43 order-27 timeouts are still unexplained, pending the full run. Next: parity prefilter in the pipeline, literature check.

## 2026-12-15 obstruction coverage at order 25
[notes/obstructions25.md](notes/obstructions25.md): parity (Brinkmann Cor. 4.2, not new; sat-timeouts27.md corrected) plus diameter-4 non-caterpillar (Stefanec) explain 1,684 of 36,903 non-α trees (4.6%) but 44% of the SAT time on them. The rest are not spider-like: up to 7 legs, their leg counts match the hard α-trees. Diameter 5 separates best (4,290 non-α vs 108 α), so a diameter-5 obstruction is the next target.

## 2026-12-15 diameter 5 (notes/diameter5.md)
All 131,583 diameter-5 shapes on 7–26 vertices are classified from the archived lists; no published α characterization was found. Non-α comes from imbalance, one center with a single fork. Exact conjectured rule with 0 exceptions through 26: a pendant 2-path on one center gives non-α iff the other center has ≥3 forks or ≥2 forks with ≥2 leaves (753 of 4,290 at order 25). The general case depends on both full leaf profiles and is not monotone. Next: prove the pendant-path rule.
- 2026-12-15: froze the order-27 forecast for the diameter-5 pendant-path rule ([predictions27-diam5.md](notes/predictions27-diam5.md)): 1,254 shapes, 1,212 predicted non-α. Score after the order-27 timeouts are decided.
- 2026-12-15: pendant-path rule PROVED (notes/diameter5.md): a center with s forks plus a pendant 3-path is α iff s = 1, or s = 2 with a 1-leaf fork. Independent referee found no gap, and brute force agrees on all 128 family trees up to 14 vertices.

## 2026-12-15 order-20 inversion census
[Results and derivation](notes/inversions/order20/README.md). All 3,374 witnesses checked. Brinkmann decided 3,372 deficits directly, two by published degree-column subtraction. There are 126 reversals, none within the pendant-path family of 69b8ef9. A divisibility identity explains the first reversal at 18. Local files in ~/graceful25/twenty.YIr6Qt. Next test for within-family reversals at 21. Order-27 SAT unchanged.
- 2026-12-15: faster alpha SAT built ([sat-speedups.md](notes/sat-speedups.md)): proved prefilter, mirror symmetry break, sum-equation automaton. 0 disagreements on all trees of orders 7-15. A first 10-tree timing is about 10x faster and decides two 900 s timeouts in 3 s. The full 480-tree benchmark waits for the order-27 run to finish.
- 2026-12-15: adversarial review of the pendant-path theorem (merged into main, notes/adversarial/pendant-path.md): survived. Independent exhaustive search to order 21, SAT closes the 16 undecided order-22 shapes, no prior source in 11 searches. The one written gap (Step 3 ii) is filled in notes/diameter5.md.
- 2026-12-15: read five secondary sources for Rosa 1967 and Huang–Kotzig–Rosa 1982 ([literature-hkr.md](notes/literature-hkr.md)). Diameter-4 non-α is HKR 1982, not Stefanec 2009; attributions fixed. HKR's subdivision theorem is a case of the parity lemma. Van Bussel 2000's table of non-α trees by order and diameter matches the archive in every cell to order 18. Nothing found implies the pendant-path rule. Originals need interlibrary loan (a job for Alex).
- 2026-12-15 evening: order-27 classification complete. 92,696 non-α trees: 92,275 SAT-UNSAT, plus 421 timeouts all decided UNSAT (332 by parity, 89 by alpha_sat_fast). All 19,601 SAT labelings rechecked, counts reconcile to A000055(27). Frozen non-α geometry forecasts: 5 of 5 hit ([results27.md](notes/geometry/results27.md)). Diameter-5 pendant-path forecast: 1,212 of 1,212, 0 misses. Still to score: the inversion forecast in notes/inversions/README.md, which needs the order-27 move map and gracious witnesses.
- 2026-12-15: SAT speedup benchmark on 480 order-27 trees ([sat-speedups.md](notes/sat-speedups.md)): 23.67 CPU-h in the run against 0.36 CPU-h with alpha_sat_fast (about 65x). All 60 run timeouts decided, 0 SAT/UNSAT disagreements in any variant. The sum equation is the main gain, the mirror break adds about 1.5x, and the prefilter is redundant once the sum is on. Recommend alpha_sat_fast for order 28.
- 2026-12-15: frozen order-27 inversion forecast scored ([inversions README](notes/inversions/README.md)): 3 of 3 hit. Median common I is 12 < 14 < 16 for D = 1, 2, 3. The unmatched pair score is 60.05% and the matched one 46.65%. The matched score keeps falling (52.1, 48.2, 46.7), so within matched shapes depth no longer predicts more inversions. Every frozen order-27 forecast is now scored.
- 2026-12-15: the post-hoc order-26 rule "depth ≥ 4 implies at least 7 identical nontrivial branches at one vertex" (never frozen) fails once at 27: 36 of 37 trees fit, and the exception is a degree-10 hub with 6 forks and 4 legs ([repeat-check.md](notes/geometry/repeat-check.md)).
- 2026-12-15: solver portfolio, steps 1-2 of the outside plan ([portfolio.md](notes/portfolio.md)). All 12 solvers sit behind one `n;edges` input and one JSONL output (FOUND / NONE with proof / BUDGET, work count, budget, commit), with a shared checker that imports no solver code. The three outside solvers (og_direct, og_restart, sem_direct) are vendored with provenance. Order limits lifted: graceful 25 to 4-31, gracious 27 to 31, sem_core 23-26 to 10-31, vendored to 127, with no change at order 25. End-to-end test: 1,768 records, 0 checker failures, 0 α disagreements. Next: step 3, matched-budget reruns on the 22-26 leftovers.
- 2026-12-15: portfolio step 3 ([portfolio.md](notes/portfolio.md#step-3-matched-budget-reruns-2026-12-15)). Ran 12 solvers × 3,000 trees (orders 22-26, leftovers plus uniform) at about 10 s per tree; cost table in ~/graceful25/portfolio/step3/cost.tsv. α: alpha_sat_fast decides all at 0.42 s/tree; the per-tree best is 0.18 s, so a selector can gain at most 2.3x. Graceful, gracious and odd are already near zero; SEM has the most headroom. Found and fixed: history N.input at 22-24 is a candidate set, not the non-α list. The sample labels are fixed, and diameter-5 non-α goes 20,630 to 20,466 (pendant theorem unaffected; family candidates at 22-24 all UNSAT).
- 2026-12-15: froze [predictions-residue.md](notes/predictions-residue.md) before measuring orders 22-27: does the non-α residue's difficulty (CaDiCaL conflicts, after proved certificates) get more predictable from structure (F1), more concentrated (F2), while certified coverage shrinks (F3)? Baseline seen: orders 14-19. From now on every forecast is frozen before measuring.
- 2026-12-15: scored the frozen residue forecast ([predictions-residue.md](notes/predictions-residue.md#results-scored-2026-12-15-after-the-freeze)): F1 miss, F2 hit, F3 hit. Shape predicts residue difficulty at a steady Spearman ρ near 0.8 (0.82 at 23, 0.81 at 27), not a rising one. The hardest 1% take a rising share (5.1% to 6.2%), and proved rules decide a falling share (11.5% to 4.4%). No tree hit the 600 s cap; UNSAT counts at 22-24 match the archive. Next, unscored: look for another linear invariant in the hardest residue trees.
- 2026-12-16: unscored follow-up to the residue study ([residue-modq.md](notes/residue-modq.md)): an exact mod-q version of the sum equation (distinct labels, q = 2..8) blocks 2 of 220,739 residue trees at orders 22-27, so mod 3 or 4 is not the missing invariant. The two (order 27) give a candidate rule with a short proof: if every degree of T is 1 mod 4 and |T| is 6 mod 8, the subdivision of T has no α-labeling (mod-4 companion to the HKR subdivision theorem; novelty unchecked). Candidate pattern for a future frozen test: about half the hardest 1% have all leaves in one class, against 13-15% of the rest.
- 2026-12-16: froze [predictions-leafside.md](notes/predictions-leafside.md) for order 28: one-sided trees (all leaves in one class) are at least 30% of the hardest 1% of the residue (G1), at least 2.5x their share in the rest (G2), and have a higher median (G3). Baseline 22-27 disclosed: G1 6/6, G2 5/6, G3 5/6. Waits on an order-28 classification, not scheduled.
- 2026-12-16 09:44: started the order-28 run in ~/graceful25/alpha/full28 ([script](notes/runs/full28-run.sh)): 2,023,443,032 trees, the two pinned alpha_edge stages (binaries match the order-27 hashes), then the frozen residue_measure.py on the stage-2 leftovers, deciding each SAT/UNSAT and recording conflicts. 26 of 32 threads at low priority, leaving headroom. Estimate 14-20 h. Afterwards: rerun any 600 s timeouts longer, recheck SAT labelings, then score predictions-residue.md (23-28) and predictions-leafside.md.
- 2026-12-16 22:43: order 28 classified in 12.9 h: 2,023,443,032 trees, 312,334 stage-2 leftovers, 167,371 alpha and 144,963 non-alpha (4,357 by certificate, 140,606 by search). No 600 s timeouts. Non-alpha grows 1.56x from 27. The UNSAT search answers are solver verdicts with no proof. Scored the frozen forecasts: [residue](notes/predictions-residue.md#order-28-scored-2026-12-16) F1 miss, F2 hit, F3 hit (same as at 27; rho stays near 0.80), and [leaf-side](notes/predictions-leafside.md#result-scored-2026-12-16) G1 miss (0.286 < 0.30), G2 miss (2.23 < 2.5), G3 hit. Labeling check of the 167,371 alpha trees is running (alpha_sat_fast, then check_sat_labels.py).
- 2026-12-17: all 167,371 order-28 alpha labelings pass the independent check (check_sat_labels.py). The alpha side of the order-28 classification is verified; the non-alpha side rests on solver verdicts.
- 2026-12-31: froze [predictions-degree.md](notes/predictions-degree.md). The per-j sum bound can never block a tree (Chebyshev), so the frozen test imposes every j at once on the two degree lists. Bars for orders 22-28: blocked share at 28 at least 0.25 (H1), not below 22 (H2), blocked trees easier than open ones at every order (H3). Baseline 13-18 disclosed: 25-37% of the residue blocked, no alpha tree blocked.
- 2026-12-31: scored [predictions-degree.md](notes/predictions-degree.md#results-scored-2026-12-31): H1 miss (blocked share at 28 is 0.167, bar 0.25), H2 miss (0.340 at 22 falls to 0.167), H3 hit. No known alpha tree blocked (236,522 checked). The 60 s cap leaves 18.4% of the order-28 residue undecided, so the true share there is 0.167-0.351 and the decline is not established. With the sieve, 19.2% of order-28 non-alpha trees are explained against 3.0% by proved rules; those blocks are solver verdicts. Open: settle the capped degree pairs (post hoc, does not change the scores).
- 2026-12-31: settled all 725 capped degree pairs ([note](notes/predictions-degree.md#capped-pairs-settled-2026-12-31-post-hoc-does-not-change-the-scores)): every one is blocked. The apparent decline was the 60 s cap. The true blocked share of the residue is flat at 0.346-0.354 over orders 22-28, and the sieve plus proved rules explain 37.1% of order-28 non-alpha trees. H1 and H2 stay misses under the frozen rule. Next candidates: freeze the flat-share pattern for order 29, and look for a hand-provable rule behind the blocked degree pairs.
- 2026-12-31: froze [predictions-flat.md](notes/predictions-flat.md): on a 1-in-16 hash sample of order 29 (about 342M trees), the sieve blocks 33.5-36.5% of the residue (J1). Started the run in ~/graceful25/alpha/sample29 on 24 threads at low priority.
- 2026-12-31: the crowding rule ([note, with proof](notes/crowding.md)), found from minimal blocked cores. A vertex that misses only t vertices of the other class limits how many non-leaves that class can have; t = 0 gives the Huang-Kotzig-Rosa diameter-4 condition. Proof reviewed from outside the same day: statement correct, two write-up repairs made. Novelty open; Shiue and Lu 2012 still to be read in full. Hand-proved coverage at order 28 rises from 3.0% to 6.9% of non-alpha trees. It explains 11.5% of the trees the sieve blocks, so most of the sieve's 35% still has no hand proof.
- 2026-12-31: proof logs for the sieve's blocks at 22-28 are being generated and checked with a new independent checker (analysis/rup_check.cpp, degree_prove.py; output ~/graceful25/residue/degree/proof). Still running.
- 2026-12-31: every sieve block at orders 22-28 is certified ([note](notes/predictions-degree.md#proofs-for-every-block-2026-12-31)): 16,735 checked solver proofs, 150 exact-sum, 1 by cases, 0 failures. This supersedes "solver verdicts without proof logs" for the blocks. The order-29 sample run is still in its first stages.
- 2027-01-01: order-29 1-in-16 sample scored ([note](notes/predictions-flat.md#result-2027-01-01)): J1 hit, blocked share 0.3609 (s.e. 0.0040) in the frozen band [0.335, 0.365]. It is the highest share since order 22 and 2.7 s.e. above 0.350, so "stays near 35%" holds but "constant" is in doubt. Supersedes "order-29 run still in its first stages".
