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
