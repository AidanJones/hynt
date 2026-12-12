# Independent calibration check — 12 December 2026

`hynt-8hh` checks the two maize-cob calculations against unmodified **IOSACal
0.7.0**. Annual normal-age probabilities agree to floating-point precision at a
wide cutoff. Native interval endpoints differ because the programs select their
boundary probability differently. This verifies a numerical implementation under
shared assumptions, not the original laboratory records or mapped arrival dates.

## Reproducible setup

[IOSACal 0.7.0](https://pypi.org/project/iosacal/0.7.0/), by Stefano Costa and
contributors, is an independently developed calibration implementation.
[Documentation](https://c14.iosa.it/en/stable/) and
[software citation](https://doi.org/10.5281/zenodo.630455).

The optional adapter is `pipeline/radiocarbon_check.py`; its report is
`pipeline/radiocarbon-independent-results.json`. The adapter and its tests are
GPL-3.0-or-later. IOSACal is installed externally, unmodified and not vendored.
The viewer and normal data build do not import this research tool.
[Licences](pipeline/LICENCES.md).

`pipeline/requirements-calibration-check.txt` pins the scientific environment
separately from normal development requirements. The check rejects version drift
and changed IOSACal core/HPD source files. Reviewed wheel SHA-256:
`c2c03f1ef0d9c8b662e189ade7d07daac71540887a7623e615b203b07471c78e`.
The report records source hashes, dependency versions, Python/platform, the
Atlas calculation hash and adapter hash.

Both programs read the **same pinned official IntCal20 file**, rather than
substituting a bundled curve. Each specimen is calibrated independently from its
existing raw age/error, with annual interpolation of curve means/SDs and a
Gaussian normal-age likelihood. IOSACal runs through its public
`R(...).calibrate(...)` API. No third-party code or threshold logic is changed.

The check uses IOSACal's default **5 lab SDs** cutoff, then 8 and 12. These are
numerical calculation windows, not historical confidence bounds. Missing years
contribute zero when comparing distributions; they are not dropped from the
denominator. Total variation is half the sum of absolute annual probability
differences. The acceptance tolerance at cutoff 12 is `1e-12`. Reports and plots
stay outside `atlas/`.

## Results

| Sample | Total variation, cutoff 5 | Cutoff 8 | Cutoff 12 |
| --- | ---: | ---: | ---: |
| D10 / Beta-132510 | 1.4482e-6 | 5.2588e-13 | 1.1149e-16 |
| C9 / Beta-132511 | 1.2922e-6 | 1.0814e-14 | 1.5018e-16 |

The small default-cutoff difference comes from tail truncation and subsequent
normalization. Widening the window removes it to floating-point precision. At
cutoff 12, maximum differences at any annual point are below `6e-18`.

![The Atlas and IOSACal annual densities overlap for both specimens.](benchmarks/radiocarbon-independent-check.svg)

### Native highest-density intervals

| Sample | Atlas retained mass | Native IOSACal retained mass, cutoff 12 | Additional Atlas annual point |
| --- | ---: | ---: | --- |
| D10 | 95.4049948927% | 95.3136912566% | 6175 cal BP (4226 BCE in the project convention) |
| C9 | 95.4517186497% | 95.3796274319% | 6161 cal BP (4212 BCE in the project convention) |

IOSACal 0.7.0's native HPD implementation selects points **strictly greater than**
its threshold probability. Atlas keeps points **at or above** the threshold,
including ties, to retain at least the requested 95.4%. Here that changes one
annual endpoint in the oldest interval of each sample. Other selected intervals
agree. Native results and actual masses remain in the report; they are not
rewritten to imply an exact 95.4% result.

Applying Atlas selection to IOSACal's wide-cutoff density reproduces Atlas's
ranges and shares. This diagnostic reuses Atlas selection; it is not a second
independent HPD implementation. Native IOSACal ranges are the independent result.

### Calendar labels

Numerical comparison uses **calendar BP**. IOSACal's native CE formatter uses
`1950 - calBP`, prefixing a negative value as BCE. Atlas converts that astronomical
year to its civil convention without year zero. The report retains native labels
and raw BP endpoints, while its civil bounds use the project conversion
consistently. For these BCE dates the displayed magnitudes differ by one year.
This convention difference does not establish greater historical accuracy.
Published BC values are preserved as published, not retroactively shifted.

## Assumption review

| Issue | Finding and remaining limit |
| --- | --- |
| Likelihood | Both implementations use normal-age likelihood. Agreement does not choose it over activity-space or other error models. |
| Interpolation/error | Annual interpolation and combined lab/curve variances agree here. Physical curve uncertainty and inter-sample correlations are not independently validated. |
| Laboratory ages | Inputs match the published determinations. The [2001 article](https://doi.org/10.1073/pnas.98.4.2101) is not a full lab report; measured fractionation, detailed pretreatment and complete reporting conventions remain unverified. |
| Atmospheric curve | The [official catalogue](https://intcal.org/curves.html) identifies IntCal20 as Northern Hemisphere terrestrial. Latitude alone does not resolve growing-season/regional effects or justify a mixed curve or reservoir adjustment. |
| Archaeology | Samples are calculated independently, without a shared-harvest prior. Material growth, deposition, use, movement and technology arrival remain different events. |

`hynt-v4j` follows primary lab metadata and regional curve choice; wider provenance
work remains `hynt-re3`. No map date, probability share, spread seed, adoption
footprint or default inference changed in this pass.

## Run the optional check

Use the existing environment, or a separate Python 3.12 environment, from the
repository root. This optional tool is not added to ordinary CI:

```powershell
./.venv/Scripts/python.exe -m pip install -r pipeline/requirements-dev.txt
./.venv/Scripts/python.exe -m pip install -r pipeline/requirements-calibration-check.txt
# Fetch the pinned input once if the research cache is empty:
./.venv/Scripts/python.exe -m pipeline.radiocarbon --fetch
./.venv/Scripts/python.exe -m pipeline.radiocarbon_check --plot benchmarks/radiocarbon-independent-check.svg
```

After input and software installation, it runs offline. Output paths under
`atlas/` are rejected. The SVG was rendered and visually inspected. Ordinary CI
uses fixture-based alignment/validation tests and committed-result provenance
guards without installing IOSACal, SciPy or Matplotlib. No upstream message or
issue was sent as part of this check.
