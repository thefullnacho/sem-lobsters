# Frozen order-27 forecast: the pendant-path rule

Frozen 2026-12-15, while the order-27 SAT run was still going. No order-27 diameter-5 classification was looked at. A partial SAT output exists on disk, but it was not read for this family.

**Family.** Diameter-5 trees where one center carries nothing but a pendant 2-edge path (side [1|0], see [diameter5.md](diameter5.md)). The other center has forks F and z pendant leaves.

**Rule.** Non-α exactly when F has at least 3 forks, or at least 2 forks with 2 or more leaves.

**Prediction.** [predictions27-diam5.csv](predictions27-diam5.csv) lists all 1,254 shapes of the family on 27 vertices (fork leaf counts; z; 1 = predicted non-α). 1,212 are predicted non-α and 42 α. SHA-256 998e3dc453dcb0db641a479b40c875a418c6d16a627822487c1860a00b9e8b5d.

**Miss criterion.** Any single disagreement refutes the rule as stated: a predicted non-α shape that has an α-labeling, or a predicted α shape in the non-α set.

**Scoring**, once the order-27 non-α set is complete (every SAT timeout decided):

```sh
python3 -B analysis/diam5_pendant.py score 27 notes/predictions27-diam5.csv NONALPHA27
```

The same scorer on order 25 (non25.txt) gives 753 of 753 with no false predictions; 7–26 were checked in-sample. Training data: orders 7–26, 4,484 shapes, 0 exceptions.

**Update 2026-12-15.** The rule is now proved ([diameter5.md](diameter5.md#theorem-the-pendant-path-rule-proof-2026-12-15)), after the freeze. A miss would now point to an error in the order-27 classification or in the proof, not to a wrong guess.

**Scored 2026-12-15.** The order-27 non-α set is complete: 92,696 trees, with every timeout decided ([results27.md](geometry/results27.md)).

```
family 1254, predicted non-alpha 1212, observed non-alpha 1212; hits 1212, predicted but alpha 0, missed 0
```

- **Result.** All 1,254 shapes agree with the rule: 1,212 are non-α and 42 are α.
- **How these trees were decided.** The SAT run used `alpha_sat.py`, which knows nothing of the theorem. None of these trees was among the 421 timeouts decided by the new encodings.
