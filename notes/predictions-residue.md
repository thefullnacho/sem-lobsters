# Frozen forecast: does the leftover difficulty become more structurally predictable?

Frozen 2026-12-15, before any measurement at orders 22–27.

**The question.** Remove every non-α tree that a proved rule decides with no search. Does the difficulty of what is left get more predictable from simple structure as the order grows? If it does, proving obstructions and gaining speed is a repeatable step, not a one-off.

**Scorer.** [residue_study.py](../analysis/residue_study.py), SHA-256 `85ca0e0d…c3af`. Measurements come from [residue_measure.py](../analysis/residue_measure.py), SHA-256 `c253315a…a8a1`. Neither file changes after this commit; a change means a new study with its own freeze. Definitions are in the scorer's docstring. In short:
- **Hardness** is CaDiCaL conflicts on the full `alpha_sat_fast` encoding. Conflicts do not depend on the machine.
- **The residue** is the non-α trees that needed search.
- **Features** are 8 structural numbers: leaves, internal vertices, maximum degree, diameter, the most two-edge legs at one vertex, the most identical branches at one vertex, vertices of degree ≥ 3, and the most forks at one vertex.

**Populations.**
- **Order 27:** the complete non-α list, 92,696 trees.
- **Orders 25 and 26:** the archived complete lists (`history.t4xfXA/N.input`).
- **Orders 22–24:** every tree in the archived candidate set. That file is not a non-α list, so the SAT answers decide each tree and the scorer keeps only UNSAT.
- Any timeout leaves the study unscored, until it is decided by a longer cap.

## Baseline already seen (orders 14–19, the test run of these scripts)

| Order | Non-α | Certified share k | Residue | Top-1% conflict share c | ρ, trained on the order below |
|---|---:|---:|---:|---:|---:|
| 14 | 147 | 0.565 | 64 | 0.055 | |
| 15 | 254 | 0.488 | 130 | 0.047 | 0.568 |
| 16 | 432 | 0.405 | 257 | 0.029 | 0.641 |
| 17 | 744 | 0.337 | 493 | 0.027 | 0.638 |
| 18 | 1,251 | 0.267 | 917 | 0.038 | 0.645 |
| 19 | 2,080 | 0.227 | 1,608 | 0.043 | 0.703 |

**Other data seen before this freeze. None of it is a conflict count at orders 22–27.**
- Order-27 alpha_sat.py seconds by outcome and diameter, and the leg counts of its slow UNSAT trees.
- Aggregate alpha_sat_fast seconds on the 480-tree order-27 benchmark sample, and on the step-3 sample (orders 22–26).
- Order-25 certificate counts: parity 274, diam4 1,430 and pendant 753, out of 36,903. The sum pass and the order-26 and order-27 certificate counts were not tabulated.

## Forecasts

They test the hypothesis, not a confidence level. A hit supports "progressively more structurally predictable" and a miss counts against it. Grade each one separately.

| | Measure | Hit | Miss |
|---|---|---|---|
| F1 | ρ_N for N = 23..27: OLS on the order N−1 residue, Spearman correlation with log conflicts at order N | ρ_27 > ρ_23, and the Spearman trend of ρ_N against N is at least 0.7 | anything else |
| F2 | c_N for N = 22..27: share of the residue's conflicts in its hardest 1% | c_27 > c_22, and the trend is at least 0.7 | anything else |
| F3 | k_N for N = 22..27: share of non-α decided with no search | k falls at every step from 22 to 27, and k_27 < 0.10 | anything else |

**Expectations, stated before scoring.**
- **F1** follows the baseline trend.
- **F2** runs against the baseline, which shows no trend (−0.49). It is kept because it is the hypothesis's own claim that difficulty concentrates.
- **F3** says the known certificates cover a shrinking share. If true, prediction has to come from the residue's shape, not from more of the same rules.

**Order 28.** If order 28 is ever classified, the same three forecasts apply to the window 23–28 with no refit, scored by the same file.

**Exploration, not scored.** After scoring, look at the hardest residue trees. Ask whether another linear invariant blocks them the way parity does, for example the sum equation taken modulo 3 or 4. Any rule found that way is a candidate and gets its own frozen test.

## Results (scored 2026-12-15, after the freeze)

The measurement ran residue_measure.py with a 600 s cap on every candidate at orders 22–24 and every non-α tree at 25–27. No tree hit the cap. At 22–24 the UNSAT counts equal the archive's true non-α counts exactly (8,971, 14,461 and 22,940); the SAT candidates (2,313, 5,777 and 13,616) are not part of the residue. The scorer ran unchanged (hashes checked against the ones above). Raw output and the scorer's printout are in `~/graceful25/residue/main` (`N.meas`, `score.txt`, `SHA256SUMS`).

| Order | non-α | certified | k | residue | c (top 1%) | median conflicts | ρ (trained on N−1) |
|---|---|---|---|---|---|---|---|
| 22 | 8,971 | 1,033 | 0.115 | 7,938 | 0.051 | 7,115 | |
| 23 | 14,461 | 1,446 | 0.100 | 13,015 | 0.057 | 8,348 | 0.821 |
| 24 | 22,940 | 1,712 | 0.075 | 21,228 | 0.056 | 10,551 | 0.826 |
| 25 | 36,903 | 2,437 | 0.066 | 34,466 | 0.061 | 11,816 | 0.767 |
| 26 | 58,241 | 2,762 | 0.047 | 55,479 | 0.059 | 15,369 | 0.805 |
| 27 | 92,696 | 4,083 | 0.044 | 88,613 | 0.062 | 21,180 | 0.807 |

| | Result | Why |
|---|---|---|
| F1 | **miss** | ρ_27 = 0.807 is below ρ_23 = 0.821, and the trend is −0.50 |
| F2 | **hit** | c_27 = 0.062 > c_22 = 0.051, and the trend is 0.89 |
| F3 | **hit** | k falls at every step, 0.115 to 0.044, and ends under 0.10 |

**Reading, not scored.**
- F1 missed because predictability stopped rising, not because it fell apart. ρ sits near 0.8 across 23–27, above every order-15–19 value (0.57–0.70). Eight shape features rank residue difficulty well, but at these orders adding vertices does not make them rank it better. "Progressively more predictable" is not supported. "Predictable at a stable level" is what the data shows, and that is a pattern seen after looking, so it would need its own frozen test (for example on order 28).
- F2 hit against its own baseline. At 14–19 the hardest 1% showed no trend; at 22–27 its share rises from 5.1% to 6.2%. The rise is small. Difficulty is concentrating slowly, not sharply.
- F3 hit as expected. The proved rules decide under 5% of non-α trees at 27. Median residue conflicts triple from 22 to 27.
- Order 28, if classified, scores the same three forecasts on 23–28 with no refit.

## Order 28 (scored 2026-12-16)

Order 28 was classified in ~/graceful25/alpha/full28 ([run script](runs/full28-run.sh)). There were 2,023,443,032 trees. The two pinned alpha_edge stages labelled all but 312,334 of them. residue_measure.py, unchanged (hash c253315a…a8a1), then decided every leftover with a 600 s cap. No tree hit the cap. The result was 167,371 SAT and 144,963 UNSAT: 2,827 diam4, 1,530 pendant and 140,606 by search. The run took 12.9 h (stages 8.0 h, measurement 4.9 h).

**Scoring mechanics.** residue_study.py hardcodes `ORDERS = range(22, 28)`, so the frozen file cannot read order 28 by itself. A one-line wrapper imports the unchanged module (hash 85ca0e0d…c3af), sets `ORDERS`, and calls its `main()`. There is no refit and no other change. "The window 23–28" can be read two ways. Reading 1 slides the whole study by one: ORDERS 23–28, so ρ covers 24–28 and c and k cover 23–28. Reading 2 keeps ρ from 23 and c and k from 22: ORDERS 22–28. Both were run, and the verdicts agree. Output: `~/graceful25/residue/w28/score.txt`.

| Order | non-α | certified | k | residue | c (top 1%) | median conflicts | ρ (trained on N−1) |
|---|---|---|---|---|---|---|---|
| 28 | 144,963 | 4,357 | 0.030 | 140,606 | 0.063 | 27,212 | 0.805 |

| | Reading 1 (23–28) | Reading 2 (22–28) | Result |
|---|---|---|---|
| F1 | trend −0.30, ρ_28 0.805 < ρ_24 0.826 | trend −0.54, ρ_28 0.805 < ρ_23 0.821 | **miss** |
| F2 | trend 0.89, c_28 0.063 > c_23 0.057 | trend 0.93, c_28 0.063 > c_22 0.051 | **hit** |
| F3 | k falls every step to 0.030 | k falls every step to 0.030 | **hit** |

Same verdicts as at 27, now on a seventh order. Predictability does not rise, but it stays put: ρ_28 = 0.805, inside the 0.77–0.83 band of 23–27. That stable level was never frozen as a forecast, so this is a second observation of a pattern seen after looking, not a test of it. The hardest 1% now holds 6.3% of conflicts, and the proved rules decide 3% of non-α trees.

**What is checked.** The SAT side is checked by labelings. alpha_sat_fast relabelled all 167,371 SAT trees, and `analysis/check_sat_labels.py` checked each labeling with barrientos.alpha_check, which shares no code with the solver. All 167,371 passed, and the labelled trees are exactly the SAT trees (`~/graceful25/alpha/full28/sat28.lab`). The UNSAT search answers are CaDiCaL verdicts with no proof certificate. That is the same standard as the order-26 and order-27 lists, whose UNSAT results also have no checked proof logs ([results27.md](geometry/results27.md)). (Corrected 2026-12-31: this section first called order 28 weaker than 25–27, which was wrong.) The count 144,963 is the number of non-α trees at order 28 if those verdicts are right. Growth from 27 is 1.56x, in line with 1.58–1.61x at 23–27.
