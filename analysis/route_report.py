"""Compare each prepass with measured first-stage costs, aligned by input row."""

from collections import Counter
from pathlib import Path
from sys import argv


def evaluate(name, limit, cap):
    rows = []
    with open(name + ".base") as old, open(f"{name}.{limit}.{cap}.cpu") as new:
        for a, b in zip(old, new, strict=True):
            alpha, direct, status = a.split()
            k, hit, tries, cost = map(int, b.split())
            if (tries > 0) != (k <= limit) or hit not in (0, 1):
                raise ValueError("inconsistent route")
            rows.append((k, hit, tries, cost, int(alpha) + int(direct), status))
    if len(rows) != 100000:
        raise ValueError("incomplete sample")
    print(name, limit, cap, "baseline", dict(Counter(r[5] for r in rows)))
    print(
        "interior rows attempted solved CPU_s avoided_s net_s missed_before missed_after"
    )

    def summarize(label, group):
        n = attempts = hits = cost = avoided = baseline = miss = left = 0
        for _, hit, tries, ns, old, status in group:
            n += 1
            hits += hit
            attempts += tries > 0
            cost += ns
            baseline += old
            avoided += hit * old
            miss += status == "miss"
            left += status == "miss" and not hit
        print(
            label,
            n,
            attempts,
            hits,
            round(cost / 1e9, 3),
            round(avoided / 1e9, 3),
            round((avoided - cost) / 1e9, 3),
            miss,
            left,
        )
        if label == "all":
            print(
                "baseline_s",
                round(baseline / 1e9, 3),
                "paired_estimate_s",
                round((baseline - avoided + cost) / 1e9, 3),
                "saved_pct",
                round(100 * (avoided - cost) / baseline, 2),
            )

    for k in sorted({r[0] for r in rows}):
        summarize(k, (r for r in rows if r[0] == k))
    summarize("all", rows)
    fallback = Path(name + ".fallback")
    if fallback.exists():
        actual = Counter()
        costs = []
        for line, r in zip(fallback.read_text().splitlines(), rows, strict=True):
            a, b, stage = line.split()
            if (stage == "core") != bool(r[1]):
                raise ValueError("fallback uses a different policy")
            actual[stage] += 1
            costs.append(int(a) + int(b) + r[3])
        total = sum(costs)
        cheaper = sum(
            sum(costs[i : i + 250]) < sum(r[4] for r in rows[i : i + 250])
            for i in range(0, len(rows), 250)
        )
        print("cheaper_blocks", cheaper, "of", len(rows) // 250)
        baseline = sum(r[4] for r in rows)
        print(
            "replay",
            dict(actual),
            "total_s",
            round(total / 1e9, 3),
            "saved_pct",
            round(100 * (1 - total / baseline), 2),
        )


if __name__ == "__main__":
    evaluate(argv[1], int(argv[2]), int(argv[3]))
