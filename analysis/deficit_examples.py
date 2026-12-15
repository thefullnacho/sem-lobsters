"""Independent enumeration for the order-14 and order-18 examples. No solver imports."""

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
                total = (
                    sum(mids)
                    - h * hub
                    + sum(x * t for x, t in zip(mids, tips))
                    - sum(lows)
                    + hub
                )
                if abs(total - n * (n - 1) // 2) > missing * (n - 2):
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


for tips, d, inv in [
    ([0, 3, 3, 3], 1, 3),
    ([1, 1, 1, 1, 1, 2], 2, 3),
    ([1] * 5 + [6], 1, 5),
    ([1] * 5 + [2, 3], 2, 3),
]:
    assert not possible(tips, 0, d - 1) and possible(tips, 0, d)
    assert not any(possible(tips, i, 0) for i in range(1, inv)) and possible(
        tips, inv, 0
    )
    print(tips, d, inv, flush=True)
