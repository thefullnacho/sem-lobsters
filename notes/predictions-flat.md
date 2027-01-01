# Does the blocked share stay flat at order 29?

Frozen 2026-12-31, before any order-29 tree was classified or any order-29 degree pair decided.

**The pattern.** The degree sieve ([predictions-degree.md](predictions-degree.md#capped-pairs-settled-2026-12-31-post-hoc-does-not-change-the-scores)) blocks a nearly constant share of the residue: 0.349, 0.346, 0.350, 0.354, 0.352, 0.348, 0.351 at orders 22–28. This was noticed after measuring, so it needs a test on new data.

**Why order 29.** Every order-28 leftover is already measured, so a fresh order-28 sample would test nothing.

**Sample.** Order 29 has 5,469,566,585 trees. [hash_sample.cpp](../analysis/hash_sample.cpp) keeps a line when its hash is 0 mod 16, with seed 2029 fixed here. That gives about 342 million trees and, at the recent growth rate, roughly 14,000 non-α ones. The sampling error of the share is then about 0.004.

**Procedure.** [sample29-run.sh](runs/sample29-run.sh): the two pinned alpha_edge stages, then residue_measure.py (1,800 s cap), then degree_settle.py (1,800 s cap) on every degree pair. Residue means UNSAT with reason `search`, as before.

| | Hit | Miss |
|---|---|---|
| J1 | blocked share of the sampled order-29 residue is in [0.335, 0.365] | anything else |

- **No verdict while anything is undecided.** Capped trees or pairs are rerun with a longer cap, or split by cases, before scoring. That avoids the cap problem of the last study.
- **Void** if a tree with an α-labeling has a blocked pair.

**Disclosure.**
- Shares at 13–18 were 0.370, 0.281, 0.254, 0.296, 0.333, 0.333, so the flat band is a feature of 22–28 only. Orders 19–21 were not measured.
- The band is 0.350 ± 0.015, about four times the expected sampling error and about twice the spread seen at 22–28.
- The scorer was dry-run on order 17, where it prints a miss (0.333).

**Hashes (SHA-256).**
- degree_flat_score.py `cf8f1a2c003ed67d3b487f923017b42498e9eaa8908d91bc39a3176d1c70d906`
- degree_settle.py `898e857b92e00c3a6c4a61c4162423a5b345107406870c3c22ce2f2193a21a76`
- degree_sum.py `586e8b77f5a14a611a59370f2da8ad94969a9193c49b5c30a231878c63750846`
- residue_measure.py `c253315a0972b228d04da3a0c95ce250c75a3f5514f195c95906a6448e8728a1`
- hash_sample.cpp `90850695194e70d4ec13d5015a0a15bfed8bdb7baa5fbebf7cc2ee364933a5c5`
- alpha_edge and gen_layout: the binaries pinned for orders 27 and 28


## Result (2027-01-01)

**J1 hit.** The blocked share is 5,093 of 14,111 = **0.3609**, sampling s.e. 0.0040, inside [0.335, 0.365].

**It is not evidence of a constant.** 0.3609 is the highest share since order 22 and 2.7 s.e. above 0.350, the center of the band. It is 1.7 s.e. above the previous high (0.354 at order 25). The share stays near 35%, but a slow rise is possible. That was noticed after looking, so it would need its own frozen test.

| Order-29 sample | |
|---|---|
| Trees generated / sampled | 5,469,566,585 / 341,834,985 |
| Left after the two stages | 36,617 |
| With an α-labeling | 22,091 |
| Non-α: diameter 4 / pendant / parity / search | 205 / 115 / 95 / 14,111 |
| Degree pairs: blocked / open / undecided | 1,671 / 7,197 / 0 |

- No tree or pair hit its cap, so no reruns were needed. No α tree has a blocked pair.
- Not scored: 0.2817 of the hardest 1% (142 trees) are blocked.

**Deviation.** The last step of the run script failed: it read `$PWD` after a `cd`, looked for 29.meas in the wrong folder, and wrote an empty 29.keys. The same pair list was rebuilt from 29.meas and given to the unchanged degree_settle.py with the same cap and workers (15 minutes). No share had been computed before that. The script is now fixed.

**Checks.** Stage counts reconcile, the measured trees match the leftovers exactly, every pair was decided, the frozen script hashes match, and the two binaries match order 28's. The 1,671 blocks here are solver or exact-sum verdicts; they have no checked proofs, unlike those at 22–28.
