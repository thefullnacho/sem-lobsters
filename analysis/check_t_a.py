"""Check the two T(a) constructions directly from the published seed table."""
from pathlib import Path


def read_seeds():
    proof = Path(__file__).resolve().parents[1] / "notes/T_a_labelings.md"
    header, _, *rows = [line.strip("|").split("|") for line in
                        proof.read_text().splitlines() if line.startswith("|")]
    seeds = {}
    for row in rows:
        labels = {}
        for col, field in zip(header[1:], row[1:], strict=True):
            name = col.strip()
            if name.endswith(" leaves"):
                for i, label in enumerate(field.split(","), 1):
                    labels[name[0] + str(i)] = int(label)
            else:
                labels[name] = int(field)
        seeds[row[0].strip()] = labels
    return seeds


def verify(a, labels, odd):
    # Root at x and build both stars and the tail by name.
    parent = {"A": "x", "B": "x", "r": "x", "c": "r", "s": "c"}
    for hub, size in (("B", 4), ("A", a)):
        parent.update({hub + str(i): hub for i in range(1, size + 1)})
    q = len(parent)
    if labels.keys() != parent.keys() | {"x"} or len(set(labels.values())) != q + 1:
        raise ValueError(f"a={a}: wrong vertices or repeated labels")
    pairs = [(labels[u], labels[v]) for u, v in parent.items()]
    if odd:
        if not all(0 <= x < 2*q for x in labels.values()):
            raise ValueError(f"a={a}: odd-graceful label out of bounds")
        if sorted(abs(x-y) for x, y in pairs) != list(range(1, 2*q, 2)):
            raise ValueError(f"a={a}: incorrect differences")
    else:
        if sorted(labels.values()) != list(range(1, q+2)):
            raise ValueError(f"a={a}: incorrect SEM vertex labels")
        edges = [2*a + 24 - (x+y) for x, y in pairs]
        if sorted(edges) != list(range(q+2, 2*q+2)):
            raise ValueError(f"a={a}: incorrect SEM edge labels")
        if any(x+y+z != 2*q+6 for (x, y), z in zip(pairs, edges)):
            raise ValueError(f"a={a}: inconsistent magic total")


if __name__ == "__main__":
    seeds = read_seeds()
    for name, odd in (("Odd graceful", True), ("Super edge-magic", False)):
        labels = seeds[name]
        bad = labels.copy()
        bad["B"], bad["x"] = bad["x"], bad["B"]
        try:
            verify(2, bad, odd)
        except ValueError:
            pass
        else:
            raise RuntimeError("Accepted a corrupted seed")
        for a in range(2, 1001):
            if a > 2:
                labels[f"A{a}"] = a*2 + 17 if odd else a + 10
            verify(a, labels, odd)
        print(f"{name}: passed a=2..1000 and rejected swapped B,x")
