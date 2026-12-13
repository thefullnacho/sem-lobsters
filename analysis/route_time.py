"""Build a local copy with per-row process CPU timing, verify output and record timings."""

import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sample, limit, cap = sys.argv[1:4]
workers = int(sys.argv[4]) if len(sys.argv) > 4 else 8
source = Path(__file__).with_name("sem_core.cpp").read_text()
if (
    source.count("while(getline(cin,line)){") != 1
    or source.count("        else return 2;") != 1
):
    raise ValueError("Unexpected sem_core source")
source = "#include <time.h>\n" + source.replace(
    "while(getline(cin,line)){",
    """while(getline(cin,line)){
        timespec start,stop;
        clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&start);""",
).replace(
    "        else return 2;",
    """        else return 2;
        clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&stop);
        fprintf(stderr,"%lld\\n",1000000000LL*(stop.tv_sec-start.tv_sec)+stop.tv_nsec-start.tv_nsec);""",
)


def run(lines):
    p = subprocess.run(
        [binary, "1", cap, limit],
        input="".join(lines),
        text=True,
        capture_output=True,
        check=True,
    )
    result = []
    for line, out, ns in zip(
        lines, p.stdout.splitlines(), p.stderr.splitlines(), strict=True
    ):
        n, e, f, tries, _, _ = out.split(";")
        if n + ";" + e + "\n" != line or n != "25":
            raise ValueError("row mismatch")
        degree = Counter(e.replace("-", ",").split(","))
        k = sum(d > 1 for d in degree.values())
        if (int(tries) > 0) != (k <= int(limit)):
            raise ValueError("routing mismatch")
        if f:
            labels = list(map(int, f.split(",")))
            sums = sorted(
                sum(labels[int(v)] for v in edge.split("-")) for edge in e.split(",")
            )
            if sorted(labels) != list(range(1, 26)) or sums != list(
                range(sums[0], sums[0] + 24)
            ):
                raise ValueError("invalid SEM labeling")
        elif int(tries) != (int(cap) if k <= int(limit) else 0):
            raise ValueError("unexpected stop")
        result.append(f"{k} {int(bool(f))} {tries} {int(ns)}\n")
    return "".join(result)


lines = Path(sample + ".trees").read_text().splitlines(keepends=True)
with tempfile.TemporaryDirectory() as folder:
    binary = Path(folder) / "core"
    subprocess.run(
        ["g++", "-std=c++17", "-O3", "-x", "c++", "-", "-o", binary],
        text=True,
        input=source,
        check=True,
    )
    with (
        ThreadPoolExecutor(workers) as pool,
        open(f"{sample}.{limit}.{cap}.cpu", "x") as out,
    ):
        out.writelines(
            pool.map(run, (lines[i : i + 500] for i in range(0, len(lines), 500)))
        )
