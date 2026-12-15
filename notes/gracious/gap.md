# Gracious at every order from 7 to 24

This closes the gap between the published bound and [the 25–27 results](README.md). Every free tree on 7 to 24 vertices has a checked gracious labeling. By the conversion in the README, each also has an odd-graceful labeling. Trees on at most 6 vertices are caterpillars, which have α-labelings, so they are covered too.

Combined with orders 25, 26 and 27, this covers every tree on up to 27 vertices. Two caveats:
- **Order 27 is not fully certified.** Its first two solver stages kept no certificates, as noted in the README.
- **Orders 25 and 26** rest on the certified alpha pipeline plus the checked non-α witnesses.

**Published bound.** Gallian's survey (2026 edition, p. 65) reports that Grannell, Griggs and Holroyd verified every tree with at most 20 edges, which is 21 vertices. El-Zanati, Kenig and Vanden Eynden call the same labeling near α. Both groups conjecture that every tree has one. A quick search found no larger published bound. Search the literature properly before claiming one.

## Method

For each order N, Astra's history run (~/graceful25/history.t4xfXA) did three things:
1. generated every free tree once by centroid with `history_gen`;
2. ran the two alpha_edge stages;
3. checked every α certificate with `alpha_cert_check`.

Any tree left after stage two is a candidate, stored in `N.rest`. An α-labeling is gracious, so only the candidates need new witnesses.

[gracious_gap.py](../../analysis/gracious_gap.py) does three things for each candidate:
- runs Astra's [search](../../analysis/gracious.cpp) with the same three budgets as `gracious_run.sh`;
- checks every witness with its own code, without using `gracious_check.py`;
- checks the decoded tree against the candidate by re-encoding it with `leaf_io.key`.

The witness checks are:
- labels are 0 to N−1 once each;
- edge differences are 1 to N−1 once each;
- one class of the 2-colouring is lower on every edge.

A swapped-label and a duplicate-label witness were both rejected.

## Results

| N | All trees | Certified α | Candidates | Budget 1 | Budget 2 | Budget 3 | Missed |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 7 | 11 | 10 | 1 | 1 | 0 | 0 | 0 |
| 8 | 23 | 21 | 2 | 2 | 0 | 0 | 0 |
| 9 | 47 | 42 | 5 | 5 | 0 | 0 | 0 |
| 10 | 106 | 95 | 11 | 11 | 0 | 0 | 0 |
| 11 | 235 | 213 | 22 | 22 | 0 | 0 | 0 |
| 12 | 551 | 507 | 44 | 44 | 0 | 0 | 0 |
| 13 | 1,301 | 1,219 | 82 | 82 | 0 | 0 | 0 |
| 14 | 3,159 | 3,012 | 147 | 147 | 0 | 0 | 0 |
| 15 | 7,741 | 7,487 | 254 | 254 | 0 | 0 | 0 |
| 16 | 19,320 | 18,888 | 432 | 432 | 0 | 0 | 0 |
| 17 | 48,629 | 47,882 | 747 | 747 | 0 | 0 | 0 |
| 18 | 123,867 | 122,596 | 1,271 | 1,271 | 0 | 0 | 0 |
| 19 | 317,955 | 315,792 | 2,163 | 2,163 | 0 | 0 | 0 |
| 20 | 823,065 | 819,409 | 3,656 | 3,655 | 1 | 0 | 0 |
| 21 | 2,144,505 | 2,138,043 | 6,462 | 6,459 | 3 | 0 | 0 |
| 22 | 5,623,756 | 5,612,472 | 11,284 | 11,246 | 38 | 0 | 0 |
| 23 | 14,828,074 | 14,807,836 | 20,238 | 20,019 | 219 | 0 | 0 |
| 24 | 39,299,897 | 39,263,341 | 36,556 | 35,485 | 1,071 | 0 | 0 |

The whole search took 10 s. The second budget's share grows with N: 0.03% of candidates at 20, 2.9% at 24. The third budget was never needed below 27.

## Coverage checks

- **Counts.** At every order, certified α plus candidates equals the all-trees column, which matches A000055.
- **Distinctness.** The certificate keys are history_gen's raw preorder codes. Re-encoding each candidate line in that same encoding showed that all certified and candidate keys are distinct, with none shared, at every order.
- **Encodings.** These are not the diameter-centre keys of `leaf_io.key`. A sample shows about half differ, so comparisons must use one encoding.
- **What generation relies on.** That every tree is emitted exactly once rests on history_gen's centroid construction. Its totals match A000055 at every order, and its trees agreed shape by shape with NetworkX at 7–14, as recorded in [the history note](../geometry/history/README.md).

## Files

Witnesses are in ~/graceful25/gracious-gap/N.witness: one line per candidate, the `leaf_io` key, then labels in that key's preorder. Checksums are in SHA256SUMS there. To reproduce:

```sh
g++ -std=c++17 -O3 -march=native -fopenmp analysis/gracious.cpp -o ~/graceful25/gracious-gap/gracious
OMP_NUM_THREADS=6 python3 -B analysis/gracious_gap.py ~/graceful25/history.t4xfXA ~/graceful25/gracious-gap/gracious ~/graceful25/gracious-gap 7 24
```
