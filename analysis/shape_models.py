"""Run from the sample directory after shape_features.py. Predict recorded work from structure."""

import numpy as np
from scipy.stats import rankdata, spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import r2_score

data = np.load("shapes/features.npy")
(
    _,
    leaves,
    diameter,
    degree,
    concentration,
    parents,
    fan,
    leaf_bits,
    branch_bits,
    repeated,
    odd,
) = data.T
core = np.vstack([np.loadtxt(f"{name}.25.16384.cpu") for name in ["train", "test"]])
base = np.vstack(
    [np.loadtxt(f"{name}.base", usecols=(0, 1)) for name in ["train", "test"]]
)
if not np.array_equal(core[:, 0] + leaves, np.full(len(data), 25)):
    raise ValueError("wrong alignment")
targets = {"SEM_cpu_ns": base.sum(axis=1), "odd_nodes": odd, "capped_draws": core[:, 2]}
split = 100000
sym = leaf_bits + branch_bits
features = {
    "leaves": [leaves],
    "with_symmetry": [leaves, sym],
    "geometry": [leaves, diameter, degree, concentration, parents, fan],
    "all": [
        leaves,
        diameter,
        degree,
        concentration,
        parents,
        fan,
        leaf_bits,
        branch_bits,
        repeated,
    ],
}
for name, y in targets.items():
    for label, cols in features.items():
        x = np.column_stack(cols)
        model = HistGradientBoostingRegressor(
            max_iter=80,
            max_leaf_nodes=15,
            min_samples_leaf=100,
            random_state=27,
            early_stopping=False,
        )
        model.fit(x[:split], np.log(y[:split]))
        pred = model.predict(x[split:])
        print(
            name,
            label,
            f"log R2 {r2_score(np.log(y[split:]), pred):.4f} rank {spearmanr(y[split:], pred).statistic:.4f}",
            flush=True,
        )
print(
    "Within-leaf ranks, test set only. Columns: leaves, symmetry, original SEM, odd, capped draws"
)
for leaf in [10, 11, 12, 13, 14]:
    sel = (leaves == leaf) & (np.arange(len(data)) >= split)
    for tag, s in [
        ("low", sel & (sym <= np.quantile(sym[sel], 0.25))),
        ("high", sel & (sym >= np.quantile(sym[sel], 0.75))),
    ]:
        print(
            leaf,
            tag,
            int(s.sum()),
            "bits",
            round(sym[s].min(), 3),
            round(sym[s].max(), 3),
            "medians (ms,nodes,draws)",
            round(np.median(base[s].sum(1)) / 1e6, 3),
            np.median(odd[s]),
            np.median(core[s, 2]),
            "hit pct",
            round(core[s, 1].mean() * 100, 2),
        )
ranks = np.zeros((split, 4))
for leaf in np.unique(leaves[split:]):
    mask = leaves[split:] == leaf
    for i, z in enumerate([sym, *targets.values()]):
        ranks[mask, i] = (rankdata(z[split:][mask]) - 0.5) / mask.sum() - 0.5
print("correlations within leaf counts: symmetry, original SEM, odd, capped draws")
print(np.corrcoef(ranks.T).round(4))
