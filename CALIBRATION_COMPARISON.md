# Radiocarbon comparison and separate date ranges — 12 December 2026

`hynt-ao0` adds a reproducible **exploratory material-age comparison** and support
for separate probability ranges in evidence details. It does not replace the
2001 published map dates, change evidence navigation, add arrival claims or
provide subyear historical accuracy. The [independent IOSACal numerical check](INDEPENDENT_CALIBRATION_CHECK.md) is complete; primary laboratory metadata and regional curve choice remain `hynt-v4j`.

## Inputs and provenance

The two Guila Naquitz cobs retain their independent laboratory determinations
and original published calendar envelopes:

| Specimen | Conventional radiocarbon age assumed by this comparison | Published range retained on the map |
| --- | --- | --- |
| D10 / Beta-132510 | 5410 ± 40 BP | 4340–4220 BCE |
| C9 / Beta-132511 | 5420 ± 60 BP | 4355–4065 BCE |

These measurements and historical envelopes are from
[Piperno and Flannery (2001), Table 1](https://doi.org/10.1073/pnas.98.4.2101).
They are not pooled into an assumed shared harvest or archaeological phase.

The comparison uses the official **IntCal20 Northern Hemisphere atmospheric**
curve, a candidate for terrestrial maize at this northern tropical site, rather
than a marine or Southern Hemisphere curve. That choice and the conventional-age,
one-sigma-error assumptions still require specialist review for these samples.
[Official curve descriptions](https://intcal.org/curves.html) and
[Reimer et al. (2020), DOI 10.1017/RDC.2020.41](https://doi.org/10.1017/RDC.2020.41).

Input URL: `https://intcal.org/curves/intcal20.14c`.
SHA-256: `974a66649f2ac8a53e6c99e256b019ac6982f999b12dcf7193162d4c1c09168e`.
The 221,617-byte official file is cached in ignored `pipeline/raw/`; it is not
redistributed in the viewer or repository. An unexpected checksum stops use.
Author/source attribution is preserved. The original curve's terms are not
replaced by the project's dedication of its own summaries.

`pipeline/radiocarbon-results.json` records each result, raw inputs, the original
published range, curve hash and calculation-code hash. The same comparison
metadata is attached to the two curated evidence records. The code hash covers
both the calculation and its calendar-conversion module. Line endings are
normalized before hashing so Windows checkout conversion does not change the
calculation's identity. Each comparison is bound to its exact age/error inputs;
changing a laboratory value invalidates a stale result.

## Calculation

The standard-library implementation is `pipeline/radiocarbon.py`, method
`normal-age-annual-hpd-v1`. For a measured radiocarbon age `r ± s`, it linearly
interpolates curve age `mu(t)` and curve SD `c(t)` to each integral calendar-BP
point from 0 through 55,000. With `v(t) = s² + c(t)²`, weights are proportional to:

```text
exp(-(r - mu(t))² / (2 v(t))) / sqrt(v(t))
```

This uses independent Gaussian lab/curve error and a uniform calendar prior.
Log weights are shifted before exponentiation and normalized with compensated
summation. It is a normal-age research calculation, not an implementation of
OxCal's full modelling system. There is no reservoir correction, activity-space
likelihood, regional/growing-season offset, phase prior, transport lag or joint
sample model. Interpolating curve SD is an explicit numerical choice.

Annual points are ranked by probability to retain at least 95.4% of the model's
mass. All ties at the threshold are kept. Only adjacent selected annual points
are merged: gaps remain gaps. Each interval carries its own share of the total
normalized probability, rather than a separate 95.4% claim. Small overshoot is
possible on the discrete grid. Selection touching either curve boundary is
rejected instead of silently presenting a truncated calibration.

Calendar BP is converted through the project's 1950 epoch and astronomical-to-
civil conversion, skipping civil year zero. Annual grid resolution is numerical,
not one-year historical accuracy. No raw radiocarbon BP value is passed through
the calendar-BP converter.

## Results and use

| Specimen | Selected IntCal20 comparison ranges (BCE) | Probability shares |
| --- | --- | --- |
| D10 | 4346–4226; 4197–4166; 4123–4115; 4096–4065 | 81.18%; 9.06%; 0.90%; 4.26% |
| C9 | 4359–4212; 4209–4159; 4136–4054 | 70.20%; 11.82%; 13.43% |

Unrounded retained mass is 95.4049948927% for D10 and 95.4517186497% for C9.
Rounded row percentages can sum differently. Omitted calendar years have
probability below the selected density threshold, not zero probability. These
are this calculation's material-age results, not independently published
recalibrations or technology-arrival probabilities.

Open either cob's evidence details and expand **Compare IntCal20 material dates**.
The original published range remains above the comparison. Opening it leaves
the selected map year unchanged. In particular, D10 does not appear on the map
at the model's earlier 4346 BCE endpoint: its retained published observation
still begins at 4340 BCE. Comparison ranges are never promoted into spread seeds,
polity coverage, milestones or a purported date of cultivation/domestication.

The dating schema accepts an optional `comparisons` list with explicit curve,
method, grid, source, hashes, requested/retained mass and ordered interval sets.
Validation rejects unknown fields, missing provenance, unknown methods, year zero,
overlapping/unsorted ranges, adjacent ranges that should be merged, invalid
probabilities, stale lab inputs and inconsistent interval totals. Comparisons may extend beyond
the historical published envelope because they are separately labelled research;
the mapped `date_from`/`date_to` must still match the published envelope.

## Reproduce and verify

From the repository root, with the existing Python environment:

```powershell
./.venv/Scripts/python.exe -m pipeline.radiocarbon --fetch
```

Subsequent runs need no network. Add
`--distributions test-results/radiocarbon-distributions.json.gz` to export all
annual weights. This optional research output is blocked from `atlas/` and is
not a runtime dependency. To intentionally refresh the curated comparison after
review, run with `--apply`, then rebuild with `pipeline.technologies`,
`pipeline.spread` and `pipeline.report_figures --write` as usual.

Tests use independent analytic/synthetic fixtures: a linear curve reproduces a
Gaussian with combined variance; a nonmonotonic curve retains two separated
modes; ties are preserved; boundary truncation and bad input fail; BCE/CE skips
year zero. Stored provenance and map-date independence have Python/Node checks.
The desktop/mobile production-provenance journey opens the actual range table,
checks its contents and confirms that the map year stays unchanged.

`hynt-8hh` completed the independent numerical check and documented native HPD/calendar-convention differences. `hynt-v4j` follows primary laboratory metadata and regional curve choice before any decision to replace published map chronology. Wider provenance task `hynt-re3` remains active.
