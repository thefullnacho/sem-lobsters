# All three labelings for every order-25 tree in 14 minutes, and order 26 in 39

One pass generated all 104,636,890 order-25 trees and produced verified graceful, odd-graceful and SEM labelings for every one in **about 14 minutes wall** on this 32-thread machine. The α route ([alpha_edge](alpha-edge.md)) covered 99.95%. The existing per-problem solvers labeled the other 52,174 trees. An independent sample of order 26 projects a full run there at roughly 45 to 50 minutes.

## Order 25, end to end

| Step | Trees in | Labeled | Wall | CPU |
|---|---:|---:|---:|---:|
| Generate (gen_layout, WROM order) feeding stage 1 | 104,636,890 | | overlapped | 85 s |
| Stage 1: alpha_edge 300 nodes, order 0, 128 restarts | 104,636,890 | 104,253,962 | 667 s | 15,251 s |
| Stage 2: alpha_edge 1,000 nodes, order 1, 512 restarts | 382,928 | 330,754 | 714 s total, overlapped | 4,319 s |
| Fallback, odd-graceful (og_direct, then og_restart) | 52,174 | 52,174 | 74 s | |
| Fallback, SEM (sem_core, then sem_direct) | 52,174 | 52,174 | 3.4 s | |
| Fallback, graceful (graceful25) | 52,174 | 52,174 | 1.2 s | |
| Independent check of all alpha certificates | 104,584,716 | all passed | 38 s | |

Stages 1 and 2 ran as one pipe, so the generator and stage 2 overlapped stage 1. That gives 714 s for generation and both alpha stages, 79 s for the fallback and 38 s for checking. Stage 1 averaged about 23 busy cores. Solved plus left over equals A000055(25), so the generator's count matches the known total.

Every alpha record was checked by [alpha_cert_check.cpp](../analysis/alpha_cert_check.cpp), which shares no code with the solver. It rebuilds each tree from its key and confirms the alpha-labeling and both derived labelings. It rejected a test file with one flipped label bit. [alpha_fallback.py](../analysis/alpha_fallback.py) checks every fallback labeling in Python before writing it.

Outputs are in ~/graceful25/alpha/full25, with SHA256SUMS:

- c1.bin and c2.bin: 104,584,716 records of a uint64 preorder key plus 25 alpha label bytes (3.45 GB). Derive odd-graceful as lower 2f, upper 2f − 1, and SEM as lower λ − f + 1, upper f + 1.
- fallback_labels.txt: 156,522 lines, one per problem for each of the 52,174 leftovers.

## Order 26 sample

Generating all 279,793,450 order-26 trees took 231 s on one thread. Every 280th tree went through the same two stages, 999,263 in all.

| Step | Trees in | Labeled | CPU |
|---|---:|---:|---:|
| Stage 1 | 999,263 | 995,835 | 169.0 s |
| Stage 2 | 3,428 | 3,102 | 26.6 s |
| Odd-graceful fallback | 326 | 326 | 1.3 s wall on 16 processes |
| SEM: sem_direct then sem_core | 326 | 326 | 11.7 s wall on 16, then under 0.01 s |

All 998,937 alpha certificates passed the independent checker, and every fallback labeling passed a Python check. sem_core now also accepts order 26. Run alone on the 326 leftovers it labeled 313 in 0.16 s, so the full run should use it before sem_direct, as at order 25. Graceful has no order-26 fallback yet, because graceful25.cpp is fixed to order 25. Graceful labelings are already known through order 35, so the new data at order 26 is odd-graceful and SEM.

Projection for the full order 26, scaling the sample by 280:

- **Alpha stages:** about 54,800 CPU seconds. At the 23 busy cores seen at order 25 that is about 40 minutes wall, with generation overlapped.
- **Leftovers:** about 91,000 trees (0.033%). The odd-graceful and SEM fallbacks should take a few minutes, but this was not measured at full scale.
- **Storage:** about 9.5 GB for alpha certificates.

## Order 26, full run

All 279,793,450 order-26 trees now have verified odd-graceful and SEM labelings, from one run of **about 39 minutes wall**. All but 93,030 also have graceful labelings from the α route. That count equals A000055(26).

| Step | Trees in | Labeled | Wall | CPU |
|---|---:|---:|---:|---:|
| Generate feeding stage 1 | 279,793,450 | | overlapped | 236 s |
| Stage 1: 300 nodes, order 0, 128 restarts | 279,793,450 | 278,825,776 | 1,975 s | 47,084 s |
| Stage 2: 1,000 nodes, order 1, 512 restarts | 967,674 | 874,644 | 2,030 s total, overlapped | 8,806 s |
| Fallback, odd-graceful (og_direct, then og_restart) | 93,030 | 93,030 | 159 s | |
| Fallback, SEM (sem_core twice, then sem_direct) | 93,030 | 93,030 | 31 s | |
| Independent check of all alpha certificates | 279,700,420 | all passed | 105 s | |

The α stages, fallback and check took 2,030 s, 192 s and 105 s. That is close to the sample projection of 45 to 50 minutes. The leftover share was 0.033%, as in the sample. No graceful fallback ran at this order. The 93,030 leftovers have odd-graceful and SEM labelings only.

Outputs are in ~/graceful25/alpha/full26, with SHA256SUMS:

- c1.bin and c2.bin: 279,700,420 records of a uint64 preorder key plus 26 alpha label bytes (9.5 GB).
- fallback_labels.txt: 186,060 lines, odd-graceful and SEM for each leftover.
- left.txt: the 93,030 leftovers.

These extend the project's odd-graceful certificates (orders 13 to 25) and SEM certificates (orders 18 to 25, Zenodo 23918678) to order 26. No literature check for order 26 has been done yet.

## Against earlier runs

The run log in notes/odd-graceful-docs.zip shows the order-25 odd-graceful stream ran from December 9 to its finalize on December 11. The November SEM retry passes alone took 3 h 28 min for 23,458 trees ([sem-core](sem-core.md)). Those were separate pipelines on possibly different settings, so this is not a controlled comparison. The gain comes from three things: one search per tree instead of three, short capped restarts, and a fallback that only sees 0.05% of trees.

## Reproduction

gen_layout.c, og_direct.c and og_restart.c are in notes/odd-graceful-docs.zip under runs/2026-12-09-0833/attempts/stream-n25/code. sem_direct.c is the November worker source (SHA-256 starting e370ede8). Build everything into BIN.

```bash
set -eo pipefail
$BIN/gen_layout 25 \
  | $BIN/alpha_edge 25 300 0 128 --text --cert c1.bin \
  | $BIN/alpha_edge 25 1000 1 512 --text --cert c2.bin > left.txt
$BIN/alpha_cert_check 25 < c1.bin
$BIN/alpha_cert_check 25 < c2.bin
python3 analysis/alpha_fallback.py left.txt "$BIN" 28 fallback_labels.txt
```

For the order-26 sample, use `$BIN/gen_layout 26 | awk 'NR % 280 == 1'` and N = 26 for both alpha stages. alpha_fallback.py is order-25 only. Run og_direct, og_restart, sem_core and sem_direct directly on the leftovers.
