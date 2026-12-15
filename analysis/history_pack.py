"""Check each walk and its endpoint certificate, then embed all frames offline."""

import json
import sys
from pathlib import Path


def validate(frame):
    n = frame["n"]
    assert sum(frame["all"].values()) == frame["total"]
    assert sum(frame["degree"].values()) == frame["negative"]
    if "diam" in frame:
        assert sum(frame["shells"]) == sum(frame["diam"].values()) == frame["negative"]
        depth = len(frame["shells"])
    else:
        assert (
            sum(l for l, h in frame["bounds"].values())
            <= frame["negative"]
            <= sum(h for l, h in frame["bounds"].values())
        )
        depth = frame["witness"]["depth"]
    assert len(frame["movesList"]) == depth
    edges = {(0, j) for j in range(1, n, 2)} | {(j, j + 1) for j in range(1, n - 1, 2)}
    for v, p, u in frame["movesList"]:
        assert 0 <= u < n and u != v and sum(v in e for e in edges) == 1
        edges.remove(tuple(sorted((v, p))))
        edges.add(tuple(sorted((v, u))))
    labels = frame["labels"]
    assert sorted(labels) == list(range(n))
    pairs = [sorted((labels[u], labels[v])) for u, v in edges]
    assert sorted(hi - lo for lo, hi in pairs) == list(range(1, n))
    assert max(lo for lo, hi in pairs) < min(hi for lo, hi in pairs)


def gather(d):
    labels = {}
    for row in (d / "walk.labels").read_text().splitlines():
        status, _, lab, n, _ = row.split(";")
        assert status == "SAT"
        labels[int(n)] = list(map(int, lab.split()))
    frames = []
    for n in range(7, 27):
        f = json.loads((d / f"{n}.json").read_text())
        f.update(movesList=json.loads((d / f"{n}.walk").read_text()), labels=labels[n])
        frames.append(f)
    return frames


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "notes/geometry/history"
    frames = (
        gather(Path(sys.argv[1]))
        if len(sys.argv) > 1
        else json.loads((out / "frames.json").read_text())
    )
    assert [f["n"] for f in frames] == list(range(7, 27))
    for frame in frames:
        validate(frame)
    if len(sys.argv) > 1:
        (out / "frames.json").write_text(json.dumps(frames, indent=2) + "\n")
    template = Path(__file__).with_name("history_view.html").read_text()
    (out / "forest.html").write_text(template.replace("__FRAMES__", json.dumps(frames)))
