"""Time the existing two initial worker stages per tree. Run in the sample directory.
Usage: python3 route_baseline.py /path/to/worker/bin train|test [workers] [route.cpu]
"""

import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def instrument(src, dest):
    code = src.read_text()
    begin = "while (fgets(line, sizeof line, stdin)) {"
    end = "    if (ok) { printf("
    if code.count(begin) != 1 or code.count(end) != 1:
        raise ValueError("Unexpected worker source")
    code = "#include <time.h>\n" + code.replace(
        begin,
        begin
        + """
    struct timespec t0,t1;
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t0);
""",
    ).replace(
        end,
        """
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t1);
    fprintf(stderr,"%lld\\n",1000000000LL*(t1.tv_sec-t0.tv_sec)+t1.tv_nsec-t0.tv_nsec);
"""
        + end,
    )
    subprocess.run(
        ["gcc", "-O3", "-x", "c", "-", "-o", dest], input=code, text=True, check=True
    )


def run(job):
    index, lines, pre = job
    results = [[0, 0, "miss"] for _ in lines]
    pending = []
    for i, hit in enumerate(pre):
        if hit:
            results[i][2] = "core"
        else:
            pending.append(i)
    for stage, (exe, attempts, seed) in enumerate(
        [("alpha_sem", 200, index + 1), ("sem_direct", 100000, index + 100001)]
    ):
        if not pending:
            break
        p = subprocess.run(
            [tmp / exe, "300", str(attempts), str(seed)],
            check=True,
            input="".join(lines[i] for i in pending),
            text=True,
            capture_output=True,
        )
        unsolved = []
        for i, out, ns in zip(
            pending, p.stdout.splitlines(), p.stderr.splitlines(), strict=True
        ):
            n, e, f, *_ = out.split(";")
            if lines[i] != n + ";" + e + "\n":
                raise ValueError("row mismatch")
            results[i][stage] = int(ns)
            if not f:
                unsolved.append(i)
                continue
            labels = list(map(int, f.split(",")))
            values = sorted(
                sum(labels[int(v)] for v in edge.split("-")) for edge in e.split(",")
            )
            if sorted(labels) != list(range(1, 26)) or values != list(
                range(values[0], values[0] + 24)
            ):
                raise ValueError("invalid SEM certificate")
            results[i][2] = exe
        pending = unsolved
    return "".join(f"{a} {b} {stage}\n" for a, b, stage in results)


source = Path(sys.argv[1])
sample = sys.argv[2]
lines = Path(sample + ".trees").read_text().splitlines(keepends=True)
pre = [False] * len(lines)
suffix = ".base"
if len(sys.argv) > 4:
    pre = [
        bool(int(row.split()[1])) for row in Path(sys.argv[4]).read_text().splitlines()
    ]
    if len(pre) != len(lines) or not Path(sys.argv[4]).name.startswith(sample + "."):
        raise ValueError("wrong route sample")
    suffix = ".fallback"
# Every block has its own RNG seed. A stopped run can resume on a block boundary.
target = Path(sample + suffix)
start = 0
if os.environ.get("RESUME_BLOCKS") == "1":
    saved = target.read_text()
    start = saved.count("\n")
    if not saved.endswith("\n") or start % 250 or start > len(lines):
        raise ValueError("incomplete block")
with tempfile.TemporaryDirectory() as d:
    tmp = Path(d)
    for exe in ("alpha_sem", "sem_direct"):
        instrument(source / (exe + ".c"), tmp / exe)
    with (
        ThreadPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 24) as workers,
        target.open("a" if start else "x") as output,
    ):
        jobs = (
            (i // 250, lines[i : i + 250], pre[i : i + 250])
            for i in range(start, len(lines), 250)
        )
        for result in workers.map(run, jobs):
            output.write(result)
            output.flush()
