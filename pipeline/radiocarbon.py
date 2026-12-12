"""Reproducible unmodelled IntCal20 comparison; never changes map dates.

Normal-age likelihood with independent Gaussian lab/curve errors, a uniform
calendar prior and a one-year grid. This is a research calculation, not OxCal.
The original published calibration remains the mapped chronology.
"""
import argparse
import gzip
import hashlib
import json
import math
import urllib.request
from pathlib import Path

from pipeline.chronology import bp_to_civil

ROOT = Path(__file__).resolve().parents[1]
CURVE_URL = 'https://intcal.org/curves/intcal20.14c'
CURVE_SHA256 = '974a66649f2ac8a53e6c99e256b019ac6982f999b12dcf7193162d4c1c09168e'
CURVE_PATH = ROOT / 'pipeline/raw/intcal20.14c'
REPORT = ROOT / 'pipeline/radiocarbon-results.json'
METHOD = 'normal-age-annual-hpd-v1'
NOTE = ('Exploratory unmodelled calculation: Northern Hemisphere terrestrial conventional radiocarbon age, '
        'Gaussian lab/curve errors, uniform calendar prior, linear curve interpolation and annual highest-density selection. '
        'Assumes conventional ages and one-sigma lab errors. Specimens are calibrated independently. '
        'No reservoir offset, phase model or transport lag. These material-age probabilities are not technology-arrival probabilities. '
        'Annual grid resolution is numerical, not one-year historical accuracy. '
        'The original published calendar envelope still controls the map.')


def code_hash():
    sources = {name: (ROOT/'pipeline'/name).read_text(encoding='utf-8').replace('\r\n', '\n')
               for name in ('radiocarbon.py', 'chronology.py')}
    return hashlib.sha256(json.dumps(sources, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def load_curve(path=CURVE_PATH):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CURVE_SHA256:
        raise ValueError('IntCal20 checksum changed; review source before use')
    rows = []
    for line in raw.decode('utf-8').splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        bp, age, sd = map(float, line.split(',')[:3])
        if not bp.is_integer():
            raise ValueError('Curve calendar knots must be integral')
        rows.append((int(bp), age, sd))
    return sorted(rows)


def calibrate(age, sd, curve):
    """Return annual cal-BP grid points and normalized marginal weights."""
    if any(type(v) not in (int, float) or not math.isfinite(v) or not 0 < v <= 1_000_000 for v in (age, sd)):
        raise ValueError('Age and one-sigma lab error must be finite positive measurements')
    if len(curve) < 2:
        raise ValueError('At least two curve knots are required')
    for i, (bp, mu, sigma) in enumerate(curve):
        if (type(bp) is not int or bp < 0 or not all(type(v) in (int, float) and math.isfinite(v) for v in (mu, sigma))
                or sigma < 0 or (i and bp <= curve[i-1][0])):
            raise ValueError('Invalid, duplicate or unordered curve knots')
    years = list(range(curve[0][0], curve[-1][0]+1))
    logs, index = [], 0
    for bp in years:
        while index < len(curve)-2 and bp > curve[index+1][0]:
            index += 1
        a, b = curve[index], curve[index+1]
        fraction = (bp-a[0])/(b[0]-a[0])
        mu = a[1]+fraction*(b[1]-a[1])
        sigma = a[2]+fraction*(b[2]-a[2])
        variance = sd*sd+sigma*sigma
        logs.append(-0.5*((age-mu)**2/variance+math.log(variance)))
    peak = max(logs)
    weights = [math.exp(value-peak) for value in logs]
    total = math.fsum(weights)
    return years, [value/total for value in weights]


def highest_density_ranges(years, probabilities, target=0.954):
    """Retain all threshold ties; merge only truly adjacent annual points."""
    if type(target) not in (int, float) or not 0 < target < 1 or not years or len(years) != len(probabilities):
        raise ValueError('Invalid probability target or grid')
    if any(type(y) is not int or (i and y != years[i-1]+1) for i, y in enumerate(years)):
        raise ValueError('Expected contiguous annual calendar-BP grid')
    if (any(type(p) not in (int, float) or not math.isfinite(p) or p < 0 for p in probabilities)
            or not math.isclose(math.fsum(probabilities), 1, abs_tol=1e-9)):
        raise ValueError('Expected a normalized probability distribution')
    ranked = sorted(probabilities, reverse=True)
    running = 0
    for threshold in ranked:
        running += threshold
        if running >= target:
            break
    selected = [i for i, p in enumerate(probabilities) if p >= threshold]
    if selected[0] == 0 or selected[-1] == len(years)-1:
        raise ValueError('Selected probability reaches curve boundary; truncated calibration is unsafe')
    groups = []
    for index in selected:
        if not groups or index != groups[-1][-1]+1:
            groups.append([])
        groups[-1].append(index)
    ranges = [{'from_year': bp_to_civil(years[g[-1]]), 'to_year': bp_to_civil(years[g[0]]),
               'probability': round(math.fsum(probabilities[i] for i in g), 12)} for g in reversed(groups)]
    return ranges, round(math.fsum(r['probability'] for r in ranges), 12)


def comparison(dating, curve):
    years, weights = calibrate(dating['uncalibrated_bp'], dating['uncalibrated_sd'], curve)
    ranges, achieved = highest_density_ranges(years, weights)
    return {'id': 'intcal20-unmodelled', 'label': 'IntCal20 comparison - exploratory',
            'method': METHOD, 'curve': 'IntCal20', 'curve_source': 'intcal20-curve',
            'curve_sha256': CURVE_SHA256, 'code_sha256': code_hash(),
            'input_age_bp': dating['uncalibrated_bp'], 'input_sd': dating['uncalibrated_sd'],
            'grid_step_years': 1, 'requested_probability': 0.954, 'achieved_probability': achieved,
            'ranges': ranges, 'note': NOTE}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='Download the official curve, checking its pinned hash')
    parser.add_argument('--apply', action='store_true', help='Attach comparisons to the two crop records; map bounds stay unchanged')
    parser.add_argument('--distributions', type=Path, help='Optional gzip JSON of full annual research distributions, outside atlas/')
    args = parser.parse_args()
    if args.distributions and (ROOT/'atlas').resolve() in args.distributions.resolve().parents:
        parser.error('Research distributions must stay outside the published atlas')
    if args.fetch:
        raw = urllib.request.urlopen(CURVE_URL, timeout=40).read()
        if hashlib.sha256(raw).hexdigest() != CURVE_SHA256:
            raise ValueError('Downloaded curve checksum changed')
        CURVE_PATH.parent.mkdir(exist_ok=True)
        CURVE_PATH.write_bytes(raw)
    curve = load_curve()
    curated = ROOT/'pipeline/curated/technology-research-2026.json'
    data = json.loads(curated.read_text(encoding='utf-8'))
    results, distributions = [], {}
    for record in data['attestations']:
        if record['id'] not in ('farming-guila-naquitz-d10', 'farming-guila-naquitz-c9'):
            continue
        dating = record['dating']
        result = comparison(dating, curve)
        results.append({'attestation': record['id'], 'lab_id': dating['lab_id'],
                        'uncalibrated_bp': dating['uncalibrated_bp'], 'uncalibrated_sd': dating['uncalibrated_sd'],
                        'published_range': [dating['calibrated_from_year'], dating['calibrated_to_year']],
                        'comparison': result})
        if args.distributions:
            years, weights = calibrate(dating['uncalibrated_bp'], dating['uncalibrated_sd'], curve)
            distributions[record['id']] = {'cal_bp': years, 'probabilities': weights}
        if args.apply:
            dating['comparisons'] = [result]
            dating['calibration_note'] = ('The calendar range above is the 2001 published result. '
                                          'Raw radiocarbon BP is not a calendar date.')
    if len(results) != 2:
        raise ValueError('Both reviewed specimens must be present')
    REPORT.write_text(json.dumps({'curve_url': CURVE_URL, 'results': results}, indent=2)+'\n', encoding='utf-8')
    if args.apply:
        data['sources']['intcal20-curve'] = {
            'title': 'IntCal20 Northern Hemisphere atmospheric calibration curve',
            'author': 'Reimer et al. (2020), Radiocarbon 62(4), 725-757', 'url': 'https://intcal.org/curves.html',
            'locator': 'Official IntCal20 curve; DOI 10.1017/RDC.2020.41. Pinned download and calculation hashes accompany exploratory comparisons. Not a new source date or arrival model.'}
        for record in data['attestations']:
            if record.get('dating', {}).get('comparisons') and 'intcal20-curve' not in record['sources']:
                record['sources'].append('intcal20-curve')
        curated.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    if args.distributions:
        args.distributions.parent.mkdir(parents=True, exist_ok=True)
        args.distributions.write_bytes(gzip.compress(json.dumps(distributions, separators=(',', ':')).encode(), mtime=0))
    for row in results:
        print(row['lab_id'], row['comparison']['ranges'])


if __name__ == '__main__':
    main()
