# A forest in motion

[Watch the animation](forest.gif) · [Download the offline explorer](forest.html?raw=1) · [Frame data and verified routes](frames.json)

Open the downloaded HTML in a browser. Choose an order with the slider or arrow keys. **Population** compares the diameter distributions and the cuts through the leaf-move network. **Walk one tree** starts at a deepest shape. Move the leaves one by one to reach a checked α-labeling.

![Population history at 7 through 26 vertices, followed by a five-move route to an alpha tree](forest.gif)

## Two different steps

A move detaches a single leaf and attaches it elsewhere. Isomorphic results count once. The depth of a shape is the smallest number of moves to any tree admitting an α-labeling. The maximum over all shapes follows a staircase in the measured range.

| Vertices | Maximum depth |
|---|---:|
| 7–10 | 1 |
| 11–14 | 2 |
| 15–18 | 3 |
| 19–22 | 4 |
| 23–26 | 5 |

Every measured maximum equals floor((n − 3)/4). At every order tested, a hub with as many two-edge legs as possible, plus one direct leaf for even n, attains this maximum. Other shapes can tie. This is a finite observation, with no claim of a general bound or novelty. The formula was spotted during reconstruction. It does not change either order-27 forecast.

The [diameter cut](../predictions27.md) is a different measurement. Its minimum is at 4–5 for orders 10–14, 5–6 for 15–21, 6–7 at 25 and 7–8 at 26. At 21 the two leading ratios are 5373/33025 and 171/1051, separated by about 0.00000726. At 7–9 no split has positive volume on both sides. **Orders 22–24 have no cut score here.** The observations do not establish a continuous drift.

## How the frames were checked

The [Brinkmann et al. tables](https://dmtcs.episciences.org/articles/569/download) in Appendix A supply reference totals for non-α trees. We used the existing [definitions of moves, cuts and distances](../README.md). The [all-tree counts](../../../analysis/diameter_counts.py) use the vertex or edge at the center of each tree.

- **7–21.** Generated all unordered free trees by centroid decomposition, checked positive certificates, then used the existing SAT encoding for the remaining trees. Totals matched the published count at every order. The generator agreed shape by shape with NetworkX at 7–14.
- **22–24.** Used the published total and maximum-degree counts. Individual classifications are partial. Two order-22 batch attempts ended with signal 15, leaving 6,480 completed rows. We used those rows and targeted neighborhoods. The pale bars show possible ranges for diameter counts. Within each maximum-degree class, subtract known negatives from the required count. If r negatives remain to be assigned among u undecided shapes, of which b have a given diameter, the number added at that diameter lies between max(0, r − (u − b)) and min(r, b). Sum these marginal bounds across classes. The right panel switches to maximum degree.
- **25–26.** Recomputed from the [existing baselines](../predictions27-nonalpha.md). The archived order-25 classification includes 39 inferences from published counts. [Treating all 39 as exits](../repeat-check.md) leaves the maximum depth unchanged.

### A maximum without a complete classification

For each partial order take the candidate set left after two solver stages. Every shape outside the set has a verified α-labeling. The maximum distance out of the candidate set therefore bounds the true maximum depth from above. To match that bound D, take a deepest candidate and test every distinct tree reachable in fewer than D moves, including itself.

| Order | Candidates | Upper bound D | Radius checked | Distinct shapes classified UNSAT |
|---|---:|---:|---:|---:|
| 22 | 11,284 | 4 | 3 | 96 |
| 23 | 20,238 | 5 | 4 | 299 |
| 24 | 36,556 | 5 | 4 | 322 |

The independent direct-move generator and the candidate graph returned identical neighborhoods. Each SAT search returned UNSAT throughout the neighborhood. The two bounds therefore meet under the SAT encoding. The negative results have no independently verified proof logs. All twenty routes have separately checked positive endpoints, including the label permutation, differences and separating threshold.

## Reproduction

From the repository root, rebuild the viewer from the saved data with Python. This also replays and checks the twenty routes. The GIF export uses Pillow and headless Chrome.

```sh
python3 analysis/history_pack.py
python3 analysis/history_gif.py
```

For a new census the [driver](../../../analysis/history_run.sh) needs a C++17 compiler with OpenMP, Python with NumPy and SciPy, a Python environment with python-sat, and the existing full25 and full26 archives under ~/graceful25/alpha. It creates a new scratch directory. The historical generator and search budgets differ from those of the [frozen leftover forecast](../predictions27.md). They are used to identify α trees, never to score the order-27 predictions.

```sh
SAT_PY="$HOME/graceful25/alpha/spider/.venv/bin/python" nice -n 15 bash analysis/history_run.sh
```

The optional [small-order check](../../../analysis/history_check.py) takes the compiled history_gen path and also requires NetworkX. Files named N.proof in scratch are SAT outcome lists, without formal proof traces.
