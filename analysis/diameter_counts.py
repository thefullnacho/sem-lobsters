"""Count free trees by diameter via their unique center vertex or edge."""

from math import comb


def count(n):
    # R[h][s] counts rooted trees of size s and height at most h.
    R = [
        [0] * (n + 1),
        [0, 1] + [0] * (n - 1),
    ]  # indices 0 and 1 denote heights -1 and 0
    result = {}
    for h in range(1, n // 2 + 1):
        lower, upper = R[-2:]
        exact = [a - b for a, b in zip(upper, lower)]
        # Odd diameter 2h-1: unordered pair of height h-1 rooted halves.
        result[2 * h - 1] = sum(
            exact[i] * exact[n - i] if i * 2 < n else comb(exact[i] + 1, 2)
            for i in range(1, n // 2 + 1)
        )
        # Root with an unordered multiset of branches of height <= h-1.
        ways = [1] + [0] * (n - 1)
        for size, k in enumerate(upper):
            if k:
                new = ways.copy()
                for j in range(1, (n - 1) // size + 1):
                    mult = comb(k + j - 1, j)
                    for s in range(j * size, n):
                        new[s] += ways[s - j * size] * mult
                ways = new
        current = [0] + ways
        R.append(current)
        # Even diameter 2h requires at least two branches attaining h-1.
        result[2 * h] = (
            current[n] - upper[n] - sum(exact[i] * upper[n - i] for i in range(1, n))
        )
    return {k: v for k, v in result.items() if v}


if __name__ == "__main__":
    for n in [25, 26]:
        pop = count(n)
        print(n, sum(pop.values()), pop)
