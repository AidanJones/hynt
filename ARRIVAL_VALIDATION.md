# Held-out arrival-date baseline — 9 December 2026

`hynt-o5l` delivers an offline, reproducible benchmark for future spread models.
It does not change the inferred map, claim timing, contact penalties or speeds.
Comparison of the actual atlas terrain/contact scenarios is follow-up `hynt-of5`;
empirical terrain calibration remains `hynt-q7n`.

## Source and import

Pinhasi, Fort and Ammerman, *Tracing the Origin and Spread of Agriculture in
Europe*, PLoS Biology 3(12), e410 (2005),
[article and attribution licence](https://doi.org/10.1371/journal.pbio.0030410),
[Table S1](https://doi.org/10.1371/journal.pbio.0030410.st001),
[Supporting Text S1](https://doi.org/10.1371/journal.pbio.0030410.sd002).
The normalized dataset is `pipeline/curated/validation/pinhasi-2005-sites.json`.
The published results are `pipeline/arrival-validation-results.json`.
Neither is shipped in `atlas/`.

The read-only importer selects the 765 SITE rows (Excel rows 40–804), ignoring
35 candidate centres and two routing points. It retains source row, coordinates,
original country/region labels, period, laboratory number, material and both
reported date summaries with their SD fields. Blank cells remain null; existing
name-encoding problems are preserved. Country labels are not treated as a
verified modern-border gazetteer. Source columns and SHA-256 accompany the data.
No full workbook, article text or published distance columns are redistributed.

Raw XLS SHA-256:
`14b61716fd1f5d7df9ae546ee03ce5158e525f89479336ae98a8631eb579b531`.
Supporting Text S1 PDF SHA-256:
`9a7e0aaccef606de8f820b8f5f8d461a650febeca2049371abc4885734cbdb81`.
An unexpected workbook hash fails import for review.

## Evaluation protocol

The main evaluation excludes the 30 rows labelled Arabia, following the main
735-site study scope. Those excluded values remain available for audit. Their
CAL BP values appear equal to uncalibrated BP + 1950; this pass does not silently
correct them or establish why. The source notes identify CAL BP as Oxcal 2004
output. This legacy calibration has not been refreshed with a modern curve.

Sites are held out in fixed 10° longitude/latitude blocks (19 occupied blocks).
Training excludes the entire test block and any site within 200 km of any test
site, measured by WGS84 geodesic distance. Duplicate coordinates therefore never
cross a test/training split. This is a spatial test, not a random row split.

For each fold, the model fits reported CAL BP against distance from each of a
declared 35-point grid (20–40° N, 30–60° E, steps of 5°). The slope is constrained
to nonpositive BP per km; origin, intercept and slope minimize **training** squared
error. Held-out dates never select parameters. The candidate locations are
geometric model references, not claims of agricultural invention. Distances are
recomputed; the publication's full-data correlations and distance columns are
unused. Two baselines use the training mean date and the nearest eligible
training site's date. No published rate is supplied to any model.

## Results

All 735 eligible sites receive one out-of-fold prediction. Positive signed error
means a later predicted date than the reported date.

| Model | Site-weighted MAE (years) | RMSE (years) | Mean signed error (years) | Equal-block mean MAE (years) |
| --- | ---: | ---: | ---: | ---: |
| Training-selected distance model | 629.19 | 837.13 | 33.13 | 722.45 |
| Training mean date | 1213.29 | 1608.72 | -73.86 | 1176.09 |
| Nearest training site, outside buffer | 787.72 | 1105.36 | -197.17 | 883.82 |

The distance baseline improves on both comparisons in aggregate, but errors are
large and uneven. The block at 40–50° E, 30–40° N has 23 sites and MAE 1397.45
years. Some blocks have only one site. The JSON includes every fold's parameters,
sample sizes and metrics, and every site's prediction, errors and nearest
training reference. The protocol records both the original workbook hash and a
canonical hash of the normalized site records. Equal-block means reduce domination by densely sampled
regions but do not make the archaeological sample representative.

These are errors against **reported earliest Neolithic-context date summaries**,
not measured true arrival errors or calibrated probabilities. Charcoal/old-wood
effects, context selection, sampling, dating uncertainty and multiple phases can
all matter. CAL_SD is preserved but is not converted into a confidence interval:
the source does not supply full calibrated distributions here. No subyear arrival
precision follows. A demographic-front fit neither identifies the causal
mechanism nor supplies a universal speed for writing, iron, maths or contact.

## Reproduce and extend

Install `pipeline/requirements-dev.txt`, then run from the repository root:

```powershell
./.venv/Scripts/python.exe -m pipeline.arrival_validation
```

This uses the committed normalized dataset, needs no network and deterministically
rewrites the results JSON. To reproduce the source import, download Table S1 to
ignored `pipeline/raw/pinhasi-2005-sites.xls`, then run:

```powershell
./.venv/Scripts/python.exe -m pipeline.arrival_validation --import-xls pipeline/raw/pinhasi-2005-sites.xls
```

`tests/test_arrival_validation.py` checks held-out-date independence, cross-block
buffering, duplicate coordinates, exclusions, invalid values and published sample
provenance. Follow-up work must compare actual map scenarios without leakage,
review dating/context quality and test alternative block sizes, buffers, origin
grids and uncertainty treatments before using fitted parameters in the atlas.
