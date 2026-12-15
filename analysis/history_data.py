"""Build the historical frames from completed or count-bounded populations."""

import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from diameter_counts import count
from history_depth import ball
from leaf_io import key, load, parse
from leaf_score import measure

# Positive-deficit totals, summed from Brinkmann et al. (2012), Appendix A.
TOTAL = [
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    1,
    2,
    5,
    11,
    22,
    44,
    82,
    147,
    254,
    432,
    744,
    1251,
    2080,
    3374,
    5582,
    8971,
    14461,
    22940,
    36903,
    58241,
]
# Degree-column sums for the interval frames. The first integer is the minimum degree column.
COLUMNS = {
    21: (4, [15, 432, 1455, 1512, 998, 561, 307, 151, 84, 37, 19, 7, 3, 1]),
    22: (4, [2, 463, 1999, 2498, 1788, 1043, 568, 308, 151, 84, 37, 19, 7, 3, 1]),
    23: (
        3,
        [2, 15, 490, 2702, 3868, 3236, 1905, 1062, 571, 308, 151, 84, 37, 19, 7, 3, 1],
    ),
    24: (
        4,
        [
            2,
            497,
            3372,
            5853,
            5502,
            3506,
            1950,
            1074,
            573,
            309,
            151,
            84,
            37,
            19,
            7,
            3,
            1,
        ],
    ),
}


def bounds(info, n, root, rest):
    # Saturate each degree column only within the still undecided rows.
    decided = {}
    if n == 22:
        prefix = (root / "22.prefix").read_text().splitlines()
        assert len(prefix) == 6480
        assert [r.split(";", 3)[3] for r in prefix] == rest[: len(prefix)]
        for r in prefix:
            decided[key(parse(r))] = {"SAT": 1, "UNSAT": 2}[r.split(";")[0]]
    for r in (root / f"{n}.proof").read_text().splitlines():
        assert r.startswith("UNSAT;")
        code = key(parse(r))
        assert decided.get(code, 2) == 2
        decided[code] = 2
    known = np.array([decided.get(code, 0) for code in info[:, 0]])
    assert np.count_nonzero(known) == len(decided)
    start, columns = COLUMNS[n]
    assert sum(columns) == TOTAL[n], (n, sum(columns), TOTAL[n])
    result = {}
    for d in sorted(set(info[:, 1])):
        low = high = 0
        for j, need in enumerate(columns, start):
            group = info[:, 3] == j
            fixed = group & (known == 2)
            inside_fixed = int((fixed & (info[:, 1] == d)).sum())
            low += inside_fixed
            high += inside_fixed
            need -= int(fixed.sum())
            m = group & (known == 0)
            inside = int(np.count_nonzero(m & (info[:, 1] == d)))
            size = int(m.sum())
            assert size >= need >= 0, (n, j, size, need)
            low += max(0, need - (size - inside))
            high += min(need, inside)
        if high:
            result[int(d)] = [low, high]
    return result


def build(n, root):
    expected = TOTAL[n]
    all_diam = count(n)
    population = sum(all_diam.values())
    frame = {"n": n, "total": population, "negative": expected, "all": all_diam}
    text = root / f"{n}.input"
    binary = root / f"{n}.moves"
    exact = True
    if n <= 24:
        cert = root / f"{n}.cert"
        rest = (root / f"{n}.rest").read_text().splitlines()
        assert cert.stat().st_size == (population - len(rest)) * (n + 8)
        if n <= 16:
            rows = [
                s.split(";", 3)
                for s in (root / "early.sat").read_text().splitlines()
                if s.split(";")[3] == str(n)
            ]
            assert all(r[0] == "UNSAT" for r in rows)
            lines = [r[-1] for r in rows]
            assert lines == rest
        elif n <= 21:
            data = (root / f"{n}.sat").read_text().splitlines()
            source = (root / f"{n}.30").read_text().splitlines() if n < 21 else rest
            assert [row.split(";", 3)[3] for row in data] == source
            if n < 21:
                assert (root / f"{n}.extra").stat().st_size == (
                    len(rest) - len(source)
                ) * (n + 8)
            lines = [row.split(";", 3)[3] for row in data if row.startswith("UNSAT;")]
        else:
            lines = rest
            exact = False
    elif n == 25:
        lines = (root.parent / "alpha/full25/non25.txt").read_text().splitlines()
    else:
        lines = [
            s.split(";", 3)[3]
            for s in (root.parent / "alpha/full26/left4.sat").read_text().splitlines()
            if s.startswith("UNSAT;")
        ]
    assert not exact or len(lines) == expected, (n, len(lines), expected)
    text.write_text("\n".join(lines) + "\n")
    with text.open("rb") as inp, binary.open("wb") as out:
        subprocess.run(
            [root / "leaf_map"],
            stdin=inp,
            stdout=out,
            check=True,
            env={**os.environ, "OMP_NUM_THREADS": "3"},
        )
    info, A = load(n, len(lines), text, binary)
    frame["degree"] = dict(sorted(Counter(map(int, info[:, 3])).items()))
    if exact:
        frame["diam"] = dict(sorted(Counter(map(int, info[:, 1])).items()))
        frame.update(measure(info, A))
        if n in COLUMNS:
            first, cols = COLUMNS[n]
            assert frame["degree"] == dict(enumerate(cols, first)), frame["degree"]
    else:
        frame["witness"] = ball(root, n)
        assert frame["witness"]
        frame["bounds"] = bounds(info, n, root, rest)
        frame["candidates"] = len(lines)
        first, cols = COLUMNS[n]
        frame["degree"] = dict(enumerate(cols, first))
    return frame


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    for arg in sys.argv[2:]:
        frame = build(int(arg), root)
        (root / f"{arg}.json").write_text(json.dumps(frame) + "\n")
        print(arg, frame.get("minimizers"), frame.get("shells"), flush=True)
