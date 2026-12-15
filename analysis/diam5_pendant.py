"""Frozen order-27 forecast for the pendant-path rule (notes/predictions27-diam5.md).

Family: diameter-5 trees whose central edge c1-c2 has c1 carrying exactly one neighbour
besides c2, and that neighbour carries exactly one leaf (side [1|0]: a pendant 2-edge path
hung from c1, i.e. c2-c1-w-leaf). The other side is c2's forks F (leaf counts >= 1) and z
pendant leaves.

Rule: non-alpha iff len(F) >= 3 or at least two forks have >= 2 leaves.

  python3 -B analysis/diam5_pendant.py predict N > list.csv
      every shape of the family on N vertices: F;z;predicted (1 = non-alpha)
  python3 -B analysis/diam5_pendant.py score N list.csv NONALPHA_TREES
      NONALPHA_TREES: the complete order-N non-alpha set, lines ending 'n;a-b,...'
"""

import sys


def parts(total, most):
    if total == 0:
        yield ()
        return
    for x in range(min(total, most), 0, -1):
        for rest in parts(total - x, x):
            yield (x,) + rest


def rule(forks):
    return len(forks) >= 3 or sum(b >= 2 for b in forks) >= 2


def family(n):
    budget = n - 4  # c1, c2, w and w's leaf are fixed
    out = []
    for used in range(2, budget + 1):  # vertices in c2's forks (forks + their leaves)
        z = budget - used
        for k in range(1, used // 2 + 1):
            for f in parts(used - k, used - k):
                if len(f) == k:
                    out.append((f, z))
    return out


def side_of(g, c, other):
    return tuple(sorted((len(g[u]) - 1 for u in g[c] if u != other), reverse=True))


def describe(g):
    def ecc(s):
        d = [-1] * len(g)
        d[s], q = 0, [s]
        for x in q:
            for y in g[x]:
                if d[y] < 0:
                    d[y] = d[x] + 1
                    q.append(y)
        return d

    d0 = ecc(0)
    a = d0.index(max(d0))
    da = ecc(a)
    if max(da) != 5:
        return None
    db = ecc(da.index(5))
    c1 = next(v for v in range(len(g)) if da[v] == 2 and db[v] == 3)
    c2 = next(v for v in range(len(g)) if da[v] == 3 and db[v] == 2)
    for x, y in ((c1, c2), (c2, c1)):
        if side_of(g, x, y) == (1,):
            s = side_of(g, y, x)
            return tuple(b for b in s if b), sum(1 for b in s if b == 0)
    return None


if __name__ == "__main__":
    mode, n = sys.argv[1], int(sys.argv[2])
    if mode == "predict":
        for f, z in family(n):
            print(",".join(map(str, f)), z, int(rule(f)), sep=";")
    else:
        sys.path.insert(0, __file__.rsplit("/", 1)[0])
        from branch_effort import parse

        pred = {}
        for line in open(sys.argv[3]):
            f, z, p = line.strip().split(";")
            pred[(tuple(map(int, f.split(","))), int(z))] = p == "1"
        seen = set()
        for line in open(sys.argv[4]):
            g = parse(line)
            if len(g) != n:
                continue
            d = describe(g)
            if d is not None:
                assert d in pred and d not in seen
                seen.add(d)
        tp = sum(1 for k, v in pred.items() if v and k in seen)
        fp = sum(1 for k, v in pred.items() if v and k not in seen)
        fn = sum(1 for k, v in pred.items() if not v and k in seen)
        print(f"family {len(pred)}, predicted non-alpha {sum(pred.values())}, "
              f"observed non-alpha {len(seen)}; hits {tp}, predicted but alpha {fp}, "
              f"missed {fn}")
