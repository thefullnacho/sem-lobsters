"""Certify a depth maximum without classifying every tree in a candidate set.

Usage: run after history_data has built N.moves and N.input.
Generate the radius D-1 ball first, then run again after history_sat.
"""

import sys
from collections import Counter
from pathlib import Path

import numpy as np
from history_ball import neighborhood
from leaf_io import key, load, parse


def ball(root, n):
    txt = root / f"{n}.input"
    records = txt.read_text().splitlines()
    info, A = load(n, len(records), txt, root / f"{n}.moves")
    live = np.ones(len(info), dtype="i")
    D = 0
    while live.any():
        last = live
        live = (A @ live == info[:, 5]).astype("i")
        D += 1
        assert live.sum() < last.sum()
    # Test one witness, preferring the largest number of identical legs.
    seed = max(np.flatnonzero(last), key=lambda i: info[i, 4])
    near = np.zeros(len(info), dtype="i")
    near[seed] = 1
    for _ in range(D - 1):
        near = ((near + A @ near) > 0).astype("i")
    codes = set(info[near > 0, 0])
    assert codes == neighborhood(n, D - 1)
    lines = [s for s in records if key(parse(s)) in codes]
    assert len(lines) == len(codes)
    batch = root / f"{n}.ball"
    text = "".join(s + "\n" for s in lines)
    if not batch.exists():
        batch.write_text(text)
    assert batch.read_text() == text
    print(n, "upper bound", D, "seed", info[seed].tolist(), "neighborhood", len(lines))
    answers = root / f"{n}.proof"
    if answers.exists():
        rows = [line.split(";", 3) for line in answers.read_text().splitlines()]
        assert len(rows) == len(lines) and {key(parse(r[-1])) for r in rows} == codes
        print(Counter(r[0] for r in rows))
        assert all(r[0] == "UNSAT" for r in rows)
        return {"depth": D, "seed": int(info[seed, 0]), "ball": len(lines)}


if __name__ == "__main__":
    ball(Path(sys.argv[1]), int(sys.argv[2]))
