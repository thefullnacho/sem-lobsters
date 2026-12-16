# Solver portfolio: one interface, one checker, one log

Steps 1 and 2 of the plan to build a solver selector:
1. put every solver in the repo, behind one input and output format, with the order limits lifted;
2. report every result the same way, check it with one shared checker, and log each (tree, solver, budget) with its work count.

Steps 3 and 4 (matched-budget reruns, then fitting a selector) come next and are not done.

**Code.**
- [analysis/portfolio/solvers.py](../analysis/portfolio/solvers.py): registry, adapters and runner.
- [check.py](../analysis/portfolio/check.py): the checker, which imports no solver code.
- [test_portfolio.py](../analysis/portfolio/test_portfolio.py): end-to-end test.
- [vendor/](../analysis/portfolio/vendor/PROVENANCE.md): the three solvers that were outside the repo.

```sh
python3 -B analysis/portfolio/solvers.py list
python3 -B analysis/portfolio/solvers.py run alpha_edge cap=300 restarts=128 --workers 30 --log runs.jsonl < trees
python3 -B analysis/portfolio/solvers.py check runs.jsonl
python3 -B analysis/portfolio/test_portfolio.py
```

## Format

**Input.** One tree per line, `n;u-v,u-v,...`. Leading `;` fields are ignored, so alpha_sat output and archive lines work as they are.

**Output.** One JSON line per (tree, solver, problem, budget). Each line has three possible outcomes:

| Outcome | Meaning |
|---|---|
| FOUND | A labeling. `check.py` confirms the labeled tree is the input tree, by its canonical code, and that the labeling has the property. `solvers.run` refuses to return a record that fails. |
| NONE | Proved that no labeling exists. `proof` names how: `sat-unsat`, `parity`, `diam4`, `pendant`, `sum`, `brinkmann alpha-deficit d`, or `alpha_fix exhaustive...`. |
| BUDGET | Stopped within its budget. This proves nothing. |

**Other fields.**
- `work` is the solver's own effort count, in `work_unit`. The units differ (nodes, calls, leaf calls, seconds), so work is comparable only within one solver. Step 3 has to set matched budgets per solver.
- `seconds` is per tree where the solver reports it. Otherwise `batch_wall`, `batch_trees` and `workers` describe the batch.
- `commit` and `run_at` stamp every record.
- One α-labeling yields graceful, gracious, odd-graceful and SEM labelings. Those records carry `derived: "alpha"` and repeat the same work, so do not sum them.

## Inventory

| Solver | Source | Kind | Problems | Orders before | Orders now | Budget knobs |
|---|---|---|---|---|---|---|
| alpha_prefilter | alpha_prefilter.py | prover (theorems) | α (NONE only) | any | any | none |
| alpha_edge | alpha_edge.cpp | search | α, then all four derived | 3–31 | 3–31 | cap, order, restarts, style |
| alpha_sat | alpha_sat.py | complete (SAT) | α + derived | any | any | seconds |
| alpha_sat_fast | alpha_sat_fast.py | complete (SAT) | α + derived | any | any | seconds, prefilter, mirror, sum |
| brinkmann | multi_alphadeficit.c | complete, prints no labeling | α | 3–63, or 127 with the 128-bit build | 3–127 (picks the build) | seconds |
| alpha_fix | alpha_fix.c, alpha_fix128.c | complete (pins the label-0 vertex, tries every vertex) | α + derived | 47 / 127 | 3–127 | cap, symm |
| graceful_search | graceful25.cpp | search, fixed schedule | graceful | **25 only** | 4–31 | none |
| gracious | gracious.cpp | search | gracious, graceful, odd | **3–27** | 3–31 | tries, calls |
| og_direct | vendor/og_direct.c | search | odd | **≤ 31** | 3–127 | cap |
| og_restart | vendor/og_restart.c | search | odd | **≤ 31** | 3–127 | cap, restarts, seed |
| sem_core | sem_core.cpp | search | SEM | **23–26** | 10–31 | seed, draws, interior |
| sem_direct | vendor/sem_direct.c | search | SEM | **≤ 39** | 3–127 | cap, attempts, seed |

Not wrapped, because they are experiments rather than solvers:
- fan_search.cpp (order 25 only);
- graceful_roots.cpp, start_bench.cpp and start_scan.cpp, which are start-rule probes built on graceful25;
- the inversion and leaf-map tools, which are analysis.

## Order limits

**How the limits were lifted.**
- graceful25.cpp takes `-DORDER=K`. The portfolio builds one binary per order. The default of 25 keeps the old 64-byte record and behaviour.
- gracious.cpp: MAX went from 27 to 31.
- sem_core.cpp dispatches any order from 10 to 31.
- The vendored solvers build with `-DMAXN=128`. The only source changes are an `#ifndef` around MAXN and one fixed-size buffer in og_restart; see PROVENANCE.md.

**Regression check at order 25.** The old and new graceful25 binaries agree byte for byte on 1,500 order-25 trees, apart from the CPU-time field. The old and new sem_core agree line for line on 1,500 trees at each of orders 25 and 26, apart from the timing field. The old and new gracious agree line for line on the same 1,500 order-25 trees.

**Still limited.** The bitmask solvers (alpha_edge, graceful_search, gracious, sem_core) stop at 31 vertices. They use 32-bit label masks and 64-bit tree keys. Going higher means switching to 64-bit masks and a different key, which is a real change to each search and is not done here. The SAT deciders and the prefilter have no limit.

## Test (2026-12-15)

`test_portfolio.py` ran every solver on a fixed-seed set:
- 30 trees each at orders 12 and 20 (15 archived non-α, 15 random);
- 20 at order 27 (10 from the complete non-α list, 10 random);
- 10 random trees at order 40.

**Results.**
- 1,768 records, and every FOUND passed the checker.
- Every α answer agrees with the archive, or with the order-27 non-α list: no FOUND on a known non-α tree and no NONE on any other tree.
- graceful_search and gracious now label order-27 trees. og_direct, og_restart, sem_direct and alpha_sat_fast handle order 40.

**Caveats.**
- og_direct prints UNLABELED both when it exhausts every edge and when it hits its cap. The portfolio therefore reports BUDGET, even though an exhausted run would prove NONE. Odd-graceful labelings are conjectured to exist for every tree, so this has not mattered yet.
- brinkmann's deficit-0 answers are FOUND with `certified: false`, because the program prints no labeling.
- SAT work is in seconds, not conflicts.

## Step 3: matched-budget reruns (2026-12-15)

**Sample.** [step3_sample.py](../analysis/portfolio/step3_sample.py), fixed seed. For each order 22–26 it takes:
- 400 two-stage leftovers, from the pinned recipe used at order 27. Orders 22–24 were regenerated here: 9,911, 17,080 and 29,520 leftovers.
- 200 trees drawn uniformly from all trees of that order, by index into gen_layout's output.

That is 3,000 trees, 1,577 of them without an α-labeling.

**Budget.** About 10 s of one core per tree, for every solver ([step3_run.py](../analysis/portfolio/step3_run.py)).
- SAT and Brinkmann get a wall-clock cap.
- Count-based searches get a work cap. It is converted at the single-core rate measured on order-25 sample trees:

| Solver | Seconds per work unit |
|---|---|
| alpha_edge | 8.2e-8 per node |
| alpha_fix | 1.25e-8 per node |
| gracious | 2.7e-8 per call |
| og_direct | 1.15e-8 per node |
| og_restart | 2.3e-7 per node |
| sem_direct | 3.2e-8 per node |
| sem_core | 1.3e-7 per draw |

- graceful_search keeps its fixed schedule.

**Cost of a solve.** The solver's own per-tree seconds where it reports them, otherwise work times the rate. Data is in ~/graceful25/portfolio/step3 (`runs/`, `cost.tsv` with 77,468 rows, `par2.txt`, SHA256SUMS).

**Two bugs found and fixed during the run.**
- The graceful adapter misread the record size at orders 22 and 30, when the padding is zero. The checker stopped the run, nothing wrong was written, and it resumed after the fix.
- The sample first took α status at 22–24 from `history.t4xfXA/N.input`. At those orders that file is only the candidate set (see [the history note](geometry/history/README.md)), so 100 α trees were labeled non-α. That showed up as 296 "disagreements". The table now takes α status from the solvers' own answers and asserts that every decided α answer from the six α solvers agrees. They do, and they match the archive at 25 and 26. The same mislabeling affected the diameter-5 statistics, which are corrected in [diameter5.md](diameter5.md).

**Results.** Mean seconds per tree, scored PAR2: an unsolved tree counts 20 s. "Solved" for α means decided either way; for the other problems it means a labeling found.

| Problem | Solver | Mean s | Solved | Mean s, α trees | Mean s, non-α trees |
|---|---|---:|---:|---:|---:|
| α | alpha_sat_fast | 0.419 | 3,000 | 0.362 | 0.471 |
| α | alpha_sat | 0.900 | 2,963 | 0.361 | 1.386 |
| α | brinkmann | 2.707 | 2,675 | 1.457 | 3.835 |
| α | alpha_edge (finds only) | 13.17 | 1,024 | 5.609 | 20 |
| α | alpha_prefilter (proves only) | 19.16 | 126 | 20 | 18.40 |
| α | alpha_fix | 19.33 | 120 | 18.75 | 19.85 |
| α | **best per tree** | **0.181** | 3,000 | 0.081 | 0.270 |
| graceful | graceful_search | 0.0000 | 3,000 | | |
| graceful | gracious | 0.0004 | 3,000 | | |
| odd | gracious (derived) | 0.0004 | 3,000 | | |
| odd | og_restart | 0.045 | 3,000 | | |
| odd | og_direct | 0.170 | 2,991 | | |
| SEM | sem_core | 0.057 | 2,995 | 0.115 | 0.004 |
| SEM | sem_direct | 0.348 | 2,978 | 0.073 | 0.596 |
| SEM | **best per tree** | **0.0004** | 3,000 | 0.0004 | 0.0004 |

**What it says.**
- **α.** alpha_sat_fast is the best single solver: it decides all 3,000 at 0.42 s per tree. Picking the best solver for each tree would cost 0.18 s, so a selector has at most 2.3x to gain. That comes mostly from sending α trees to alpha_edge first (0.081 s against 0.362 s).
- **Graceful, gracious, odd-graceful.** Every tree is solved almost instantly by graceful_search or gracious. There is nothing left to select.
- **SEM.** This has the largest headroom, more than 100x on paper. The best single solver costs 0.057 s per tree; the best route per tree costs 0.0004 s, by deriving SEM from a fast α-labeling or from sem_core on non-α trees. That is cheap in absolute terms either way.
- **The expensive tail is still proving non-α.** That is where step 4 matters, and it needs the cheap α-finders tried before the prover.

**Caveats.**
- Rates were measured once, at order 25, single-threaded. Batch solvers ran with 30 threads, so the converted seconds are estimates.
- Derived routes (an α solver giving SEM) carry the full α cost.
- The 10 s cap censors only a few trees (37 for alpha_sat). PAR2 is one scoring choice among several.
