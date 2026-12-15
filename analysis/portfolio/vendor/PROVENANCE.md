# Vendored solvers

These three solvers were used by the order-25 and order-26 fallback (`analysis/alpha_fallback.py`) but were not in this repository.

| File | Problem | Original source | Original SHA-256 |
|---|---|---|---|
| og_direct.c | odd-graceful | notes/odd-graceful-docs.zip, runs/2026-12-09-0833/attempts/stream-n25/code (identical in every run folder of the zip) | see ORIGINAL.sha256 |
| og_restart.c | odd-graceful | same | see ORIGINAL.sha256 |
| sem_direct.c | SEM | ~/v3-p2/bin/sem_direct.c, the November worker's direct search (SHA-256 e370ede8…, as recorded in notes/sem-core.md) | see ORIGINAL.sha256 |

`ORIGINAL.sha256` was taken before patching.

## Patches

The only changes are to size limits. The search logic is untouched.
- `#define MAXN K` became `#ifndef MAXN` / `#define MAXN K` / `#endif`, so the portfolio can build with `-DMAXN=128`. The defaults (32, 32, 40) are unchanged.
- og_restart.c: the shuffle buffer `int ds[64]` became `int ds[MAXN]`, because it holds about n odd differences and would overflow above 65 vertices.

Line buffers are 4,096 or 8,192 bytes, which is enough for 127 vertices.
