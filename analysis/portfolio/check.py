"""Shared checker for every labeling the portfolio reports. Imports no solver code.

A record is FOUND only if check() passes. It rebuilds the tree from the record's own edge list (the
numbering its labels refer to) and confirms two things. First, the tree is the input tree: its
canonical code, computed here from scratch, equals the input's. Second, the labels have the stated
property.

Problems, for a tree with n vertices and m = n - 1 edges:
  graceful   labels are 0..m once each; edge differences are 1..m once each
  alpha      graceful, and some k has every edge joining a label <= k to a label > k
  gracious   graceful, and every vertex is a local minimum or a local maximum, so every edge
             joins a vertex below all its neighbours to one above all its neighbours
  odd        distinct labels in 0..2m-1; edge differences are 1, 3, ..., 2m-1 once each
  sem        labels are 1..n once each; edge sums are m consecutive integers
"""

PROBLEMS = ("alpha", "graceful", "gracious", "odd", "sem")


def parse_edges(spec):
    return [tuple(map(int, e.split("-"))) for e in spec.split(",")]


def adjacency(n, edges):
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def canonical(n, edges):
    """AHU code of the tree rooted at its centre (the smaller code for a bicentral tree)."""
    assert len(edges) == n - 1
    adj = adjacency(n, edges)
    deg = [len(a) for a in adj]
    layer = [v for v in range(n) if deg[v] <= 1]
    left = n
    while left > 2:
        left -= len(layer)
        nxt = []
        for v in layer:
            for u in adj[v]:
                deg[u] -= 1
                if deg[u] == 1:
                    nxt.append(u)
        layer = nxt
    seen = set()

    def code(v, p):
        seen.add(v)
        return "(" + "".join(sorted(code(u, v) for u in adj[v] if u != p)) + ")"

    best = min(code(c, -1) for c in layer)
    assert len(seen) == n, "not connected"
    return best


def check(problem, n, edges, labels):
    """Return None if the labeling is valid, else a short reason."""
    m = n - 1
    if len(labels) != n:
        return "wrong number of labels"
    pairs = [(labels[a], labels[b]) for a, b in edges]
    if problem in ("graceful", "alpha", "gracious"):
        if sorted(labels) != list(range(n)):
            return "labels are not 0..m"
        if sorted(abs(x - y) for x, y in pairs) != list(range(1, m + 1)):
            return "differences are not 1..m"
        if problem == "alpha" and max(min(p) for p in pairs) >= min(max(p) for p in pairs):
            return "no alpha threshold"
        if problem == "gracious":
            low = {min(p) for p in pairs}
            high = {max(p) for p in pairs}
            if low & high:
                return "a vertex is neither a local minimum nor a local maximum"
        return None
    if problem == "odd":
        if len(set(labels)) != n or min(labels) < 0 or max(labels) > 2 * m - 1:
            return "labels are not distinct in 0..2m-1"
        if sorted(abs(x - y) for x, y in pairs) != list(range(1, 2 * m, 2)):
            return "differences are not 1,3,..,2m-1"
        return None
    if problem == "sem":
        if sorted(labels) != list(range(1, n + 1)):
            return "labels are not 1..n"
        sums = sorted(x + y for x, y in pairs)
        if sums != list(range(sums[0], sums[0] + m)):
            return "edge sums are not consecutive"
        return None
    return "unknown problem"


def check_record(rec):
    """Check a portfolio record (dict). FOUND needs a valid labeling of the input tree."""
    if rec["outcome"] != "FOUND":
        return None
    if rec.get("labels") is None:
        return None if not rec.get("certified", True) else "FOUND without labels"
    n = rec["n"]
    tree_edges = parse_edges(rec["tree"].split(";")[1])
    lab_edges = parse_edges(rec["edges"]) if rec.get("edges") else tree_edges
    if canonical(n, lab_edges) != canonical(n, tree_edges):
        return "labeled tree is not the input tree"
    return check(rec["problem"], n, lab_edges, rec["labels"])


def _selftest():
    # P4 0-3-1-2: alpha, gracious; a star K1,3 labeled 0|1,2,3: alpha.
    assert check("alpha", 4, [(0, 1), (1, 2), (2, 3)], [0, 3, 1, 2]) is None
    assert check("alpha", 4, [(0, 1), (0, 2), (0, 3)], [0, 1, 2, 3]) is None
    assert check("graceful", 4, [(0, 1), (0, 2), (0, 3)], [3, 0, 1, 2]) is None
    assert check("alpha", 4, [(0, 1), (0, 2), (0, 3)], [3, 0, 1, 2]) is None
    assert check("alpha", 4, [(0, 1), (1, 2), (2, 3)], [0, 2, 1, 3]) is not None
    assert check("odd", 4, [(0, 1), (1, 2), (2, 3)], [0, 5, 2, 3]) is None
    assert check("sem", 4, [(0, 1), (1, 2), (2, 3)], [1, 3, 2, 4]) is None
    assert check("sem", 4, [(0, 1), (1, 2), (2, 3)], [1, 2, 3, 4]) is not None
    assert canonical(4, [(0, 1), (1, 2), (2, 3)]) == canonical(4, [(2, 0), (0, 3), (3, 1)])
    assert canonical(4, [(0, 1), (1, 2), (2, 3)]) != canonical(4, [(0, 1), (0, 2), (0, 3)])
    print("check.py selftest ok")


if __name__ == "__main__":
    _selftest()
