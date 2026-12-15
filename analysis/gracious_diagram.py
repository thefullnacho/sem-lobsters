"""Draw the saved 13-leg witness and its odd-graceful conversion."""

import csv
import math
from pathlib import Path

folder = Path(__file__).resolve().parents[1] / "notes/gracious"
with (folder / "deepest.csv").open() as f:
    row = next(r for r in csv.DictReader(f) if r["order"] == "27")
labels = list(map(int, row["gracious"].split()))
odd = list(map(int, row["odd"].split()))
assert int(row["key"]) == int("1" + "1100" * 13 + "0", 2)
low = set(labels[::2])
assert sum(a > b for a in low for b in labels[1::2]) == 22
ink, teal, orange = "#173343", "#006c60", "#ad441c"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="672" viewBox="0 0 1000 672" role="img" aria-label="Two verified labelings of the thirteen-legged spider, with all vertex labels shown.">',
    '<rect width="1000" height="672" fill="#faf9f3"/>',
    '<g font-family="sans-serif" text-anchor="middle">',
]


def text(x, y, s, size=16, c=ink):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}">{s}</text>')


text(500, 38, "One tree, two checked labelings", 27)
text(
    500,
    68,
    "Every teal vertex has a smaller label than each of its blue neighbors.",
    17,
)
for cx, values, heading in [
    (255, labels, "Gracious   ·   differences 1 to 26"),
    (745, odd, "Odd-graceful   ·   odd differences 1 to 51"),
]:
    text(cx, 111, heading, 18)

    def point(x, y, v, c):
        svg.append(f'<circle cx="{x}" cy="{y}" r="19" fill="{c}"/>')
        text(x, y + 5, v, 15, "white")

    for i in range(13):
        a = 2 * math.pi * i / 13 - math.pi / 2
        x, y = math.cos(a), math.sin(a)
        svg.append(
            f'<path d="M{cx} 330 l{x * 184} {y * 184}" stroke="#839b9a" stroke-width="2.6"/>'
        )
        point(cx + 94 * x, 330 + 94 * y, values[2 * i + 1], ink)
        point(cx + 184 * x, 330 + 184 * y, values[2 * i + 2], teal)
    point(cx, 330, values[0], teal)
text(500, 562, "Gracious labels in numerical order", 18)
for i in range(27):
    x = 58 + i * 34
    svg.append(
        f'<rect x="{x - 15}" y="579" width="30" height="32" rx="4" fill="{teal if i in low else ink}"/>'
    )
    text(x, 601, i, 14, "white")
text(500, 646, "22 blue-before-teal pairs. None of those pairs is an edge.", 18, orange)
svg.append("</g></svg>")
(folder / "spider.svg").write_text("\n".join(svg) + "\n")
