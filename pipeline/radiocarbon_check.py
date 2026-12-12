# SPDX-License-Identifier: GPL-3.0-or-later
"""Standalone optional IOSACal cross-check. No map dates or assets are written.

This research adapter uses the installed, unmodified IOSACal API. IOSACal is
not imported by the viewer, normal pipeline or regular unit-test suite.
Full GPL text: atlas/data/cultures/LICENSE.txt. See pipeline/LICENCES.md.
"""
import argparse
import hashlib
import importlib.metadata as metadata
import json
import math
import os
import platform
from pathlib import Path

from pipeline.chronology import bp_to_civil
from pipeline.radiocarbon import CURVE_PATH, CURVE_SHA256, calibrate, code_hash, highest_density_ranges, load_curve
from pipeline.technologies import load_curated, validate

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT/'pipeline/radiocarbon-independent-results.json'
REQUIREMENTS = ROOT/'pipeline/requirements-calibration-check.txt'
CUTOFFS = (5, 8, 12)
SOURCE_HASHES = {
    'iosacal/core.py': '4dd7226cb65a4a028dfd11154a1e56246ea19c00c8e25a3b98b2a108cf564d16',
    'iosacal/hpd.py': '87e8dfb20affe197d6bfddefbb636c8fa8ca0d7acaa369d188be7e3703b95c87'}
WHEEL_SHA256 = 'c2c03f1ef0d9c8b662e189ade7d07daac71540887a7623e615b203b07471c78e'


def adapter_hash():
    return hashlib.sha256(Path(__file__).read_text(encoding='utf-8').replace('\r\n', '\n').encode()).hexdigest()


def pinned_versions():
    return dict(line.strip().split('==') for line in REQUIREMENTS.read_text(encoding='utf-8').splitlines()
                if line.strip() and not line.startswith('#'))


def checked_environment():
    """Fail closed on drift rather than silently benchmarking a different tool."""
    versions = {}
    try:
        for name, expected in pinned_versions().items():
            versions[name] = metadata.version(name)
            if versions[name] != expected:
                raise ValueError(f'{name}: expected {expected}, found {versions[name]}')
        distribution = metadata.distribution('iosacal')
        for name, expected in SOURCE_HASHES.items():
            path = Path(distribution.locate_file(name))
            actual = hashlib.sha256(path.read_text(encoding='utf-8').replace('\r\n', '\n').encode()).hexdigest()
            if actual != expected:
                raise ValueError(f'Installed {name} differs from the reviewed IOSACal release')
    except metadata.PackageNotFoundError as exc:
        raise ValueError('Install pipeline/requirements-calibration-check.txt for this optional check') from exc
    return versions


def distribution_metrics(years, reference, independent):
    """Align annual cal-BP support; missing years contribute zero, not omission."""
    if len(years) != len(reference) or not years or len(set(years)) != len(years):
        raise ValueError('Invalid reference distribution')
    if any(type(y) is not int for y in years):
        raise ValueError('Calendar-BP years must be integral')
    if (any(type(p) not in (int, float) or not math.isfinite(p) or p < 0 for p in reference)
            or not math.isclose(math.fsum(reference), 1, abs_tol=1e-9)):
        raise ValueError('Reference probabilities must be normalized')
    supported, aligned = set(years), {}
    for year, probability in independent:
        if (type(year) is not int or year not in supported or year in aligned
                or type(probability) not in (int, float) or not math.isfinite(probability) or probability < 0):
            raise ValueError('Invalid independent distribution point')
        aligned[year] = probability
    if not math.isclose(math.fsum(aligned.values()), 1, abs_tol=1e-9):
        raise ValueError('Independent probabilities must be normalized')
    differences = [abs(p-aligned.get(y, 0)) for y, p in zip(years, reference, strict=True)]
    return {'total_variation': math.fsum(differences)/2, 'max_probability_difference': max(differences),
            'reference_mass_outside_independent_support': math.fsum(p for y, p in zip(years, reference, strict=True) if y not in aligned)}, aligned


def selected_bp_points(years, ranges):
    return {year for year in years if any(r['from_year'] <= bp_to_civil(year) <= r['to_year'] for r in ranges)}


def run_check():
    versions = checked_environment()
    os.environ.setdefault('MPLCONFIGDIR', str(ROOT/'test-results/matplotlib'))
    from iosacal import R
    import numpy as np

    data = validate(load_curated())
    curve = load_curve()
    rows, plot_rows = [], []
    for record in data['attestations']:
        if record['id'] not in ('farming-guila-naquitz-d10', 'farming-guila-naquitz-c9'):
            continue
        dating = record['dating']
        stored = dating['comparisons'][0]
        if stored['code_sha256'] != code_hash() or stored['curve_sha256'] != CURVE_SHA256:
            raise ValueError('Stored Atlas comparison is stale; review and regenerate it first')
        years, reference = calibrate(dating['uncalibrated_bp'], dating['uncalibrated_sd'], curve)
        local_ranges, mass = highest_density_ranges(years, reference)
        if local_ranges != stored['ranges']:
            raise ValueError('Stored ranges differ from a current calculation')
        local_points = selected_bp_points(years, local_ranges)
        scenarios = []
        for cutoff in CUTOFFS:
            result = R(dating['uncalibrated_bp'], dating['uncalibrated_sd'], dating['lab_id']).calibrate(
                str(CURVE_PATH), norm=True, cutoff=cutoff)
            pairs = [(int(y), float(p)) for y, p in np.asarray(result)]
            if any(float(y) != int(y) for y in np.asarray(result)[:, 0]):
                raise ValueError('IOSACal returned non-integral calendar-BP points')
            metrics, aligned = distribution_metrics(years, reference, pairs)
            native_ranges, native_points = [], set()
            for interval in result.intervals[95]:
                oldest, youngest = int(interval.from_year), int(interval.to_year)
                native_points.update(range(youngest, oldest+1))
                native_ranges.append({'oldest_cal_bp': oldest, 'youngest_cal_bp': youngest,
                                      'from_year': bp_to_civil(oldest), 'to_year': bp_to_civil(youngest),
                                      'probability': float(interval.conf_perc), 'native_ce_label': format(interval, 'ce')})
            # This diagnostic reuses Atlas selection on independently computed weights;
            # native IOSACal ranges above remain a separate result, never overwritten.
            aligned_ranges, _ = highest_density_ranges(years, [aligned.get(y, 0) for y in years])
            scenarios.append({'cutoff_lab_sigmas': cutoff, 'points': len(pairs), 'density_metrics': metrics,
                              'native_hpd_ranges': native_ranges,
                              'native_retained_probability': math.fsum(r['probability'] for r in native_ranges),
                              'atlas_only_selected_cal_bp': sorted(local_points-native_points),
                              'iosacal_only_selected_cal_bp': sorted(native_points-local_points),
                              'aligned_selection_matches_atlas': aligned_ranges == local_ranges})
            if cutoff == 12:
                plot_rows.append((dating['lab_id'], years, reference, aligned))
        rows.append({'attestation': record['id'], 'lab_id': dating['lab_id'],
                     'input_age_bp': dating['uncalibrated_bp'], 'input_sd': dating['uncalibrated_sd'],
                     'mapped_range': [record['date_from'], record['date_to']],
                     'atlas_ranges': local_ranges, 'atlas_retained_probability': mass, 'scenarios': scenarios})
    if len(rows) != 2:
        raise ValueError('Both reviewed samples are required')
    report = {'schema_version': 1, 'software': {'name': 'IOSACal', 'version': versions['iosacal'],
              'url': 'https://pypi.org/project/iosacal/0.7.0/', 'doi': '10.5281/zenodo.630455',
              'wheel_sha256': WHEEL_SHA256, 'source_sha256': SOURCE_HASHES, 'dependencies': versions},
              'environment': {'python': platform.python_version(), 'platform': platform.platform()},
              'curve_sha256': CURVE_SHA256, 'atlas_code_sha256': code_hash(), 'adapter_code_sha256': adapter_hash(),
              'settings': {'curve_file': 'pipeline/raw/intcal20.14c', 'calendar_grid_years': 1,
                           'normalized': True, 'native_hpd_target': .954, 'cutoff_lab_sigmas': list(CUTOFFS),
                           'density_tolerance_at_cutoff_12': 1e-12},
              'interpretation': 'Independent normal-age density check; native threshold and calendar-label conventions differ. '
                                'No independent validation of laboratory/sample assumptions or a new mapped chronology.',
              'results': rows}
    report['passed'] = all(r['scenarios'][-1]['density_metrics']['total_variation'] < 1e-12
                           and r['scenarios'][-1]['aligned_selection_matches_atlas'] for r in rows)
    return report, plot_rows


def save_plot(path, rows):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    matplotlib.rcParams['svg.hashsalt'] = 'hynt-iosacal-0.7.0-check'
    fig, axes = plt.subplots(2, 1, figsize=(10, 6), constrained_layout=True)
    for axis, (label, years, reference, independent) in zip(axes, rows, strict=True):
        keep = [(bp, p) for bp, p in zip(years, reference, strict=True) if 5900 <= bp <= 6400]
        x = [-bp_to_civil(bp) for bp, _ in keep]
        axis.plot(x, [p*100 for _, p in keep], color='#315c4c', linewidth=2, label='Atlas normal-age model')
        axis.plot(x, [independent.get(bp, 0)*100 for bp, _ in keep], color='#ab6644', linestyle='--',
                  linewidth=1, label='IOSACal 0.7.0, cutoff 12')
        axis.set(title=label, xlabel='Calendar year (BCE, no civil year zero)', ylabel='Probability per annual point (%)')
        axis.invert_xaxis()
        axis.grid(alpha=.2)
        axis.legend(loc='upper right', fontsize=8)
    fig.suptitle('Independent IntCal20 check: annual probability densities agree')
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, metadata={'Date': None})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, default=REPORT)
    parser.add_argument('--plot', type=Path, help='Optional standalone SVG/PNG outside atlas/')
    args = parser.parse_args()
    for path in (args.report, args.plot):
        if path and (ROOT/'atlas').resolve() in path.resolve().parents:
            parser.error('Research output must stay outside the published atlas')
    report, rows = run_check()
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    if args.plot:
        save_plot(args.plot, rows)
    for row in report['results']:
        widest = row['scenarios'][-1]
        print(row['lab_id'], 'cutoff-12 TV:', widest['density_metrics']['total_variation'],
              'native retained:', widest['native_retained_probability'])
    if not report['passed']:
        raise SystemExit('Independent comparison exceeded the declared tolerance')


if __name__ == '__main__':
    main()
