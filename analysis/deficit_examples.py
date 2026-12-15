"""Independent enumeration for the two order-14 examples. No solver imports."""

from itertools import combinations, permutations


def possible(tips, inversions, missing):
    n = 1 + len(tips) + sum(tips)
    h = len(tips)
    labels = set(range(n))
    for high in combinations(range(n), h):
        if sum(range(n - h, n)) - sum(high) != inversions:
            continue
        for mids in permutations(high):
            if any(
                a == b and x > y for a, b, x, y in zip(tips, tips[1:], mids, mids[1:])
            ):
                continue
            lows = labels - set(mids)
            for hub in lows:
                if hub >= min(mids):
                    continue
                diffs = {x - hub for x in mids}

                def visit(i, left, used, spent, mids=mids):
                    if i == h:
                        return True
                    for group in combinations(left, tips[i]):
                        extra = {mids[i] - v for v in group}
                        if any(d <= 0 for d in extra):
                            continue
                        count = spent + len(extra & used)
                        if count <= missing and visit(
                            i + 1, left - set(group), used | extra, count
                        ):
                            return True
                    return False

                if visit(0, lows - {hub}, diffs, 0):
                    return True
    return False


for tips, d in [([0, 3, 3, 3], 1), ([1, 1, 1, 1, 1, 2], 2)]:
    assert not possible(tips, 0, d - 1) and possible(tips, 0, d)
    assert not any(possible(tips, i, 0) for i in [1, 2]) and possible(tips, 3, 0)
    print(tips, d, 3)
