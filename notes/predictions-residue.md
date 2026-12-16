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
