"""Offline, spatially held-out Neolithic dating baseline; never a map input.

Import the checksum-pinned Table S1 once with --import-xls, then reproduce the
evaluation without downloading or opening a spreadsheet. No source distance
columns, held-out dates or uncertainty columns enter model fitting.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

from pyproj import Geod

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'pipeline/curated/validation/pinhasi-2005-sites.json'
OUTPUT = ROOT / 'pipeline/arrival-validation-results.json'
SOURCE_HASH = '14b61716fd1f5d7df9ae546ee03ce5158e525f89479336ae98a8631eb579b531'
SOURCE_URL = ('https://journals.plos.org/plosbiology/article/file?'
              'id=10.1371/journal.pbio.0030410.st001&type=supplementary')
GEOD = Geod(ellps='WGS84')
# A declared grid, not an origin chosen from full-data correlations.
ORIGINS = [(lon, lat) for lat in range(20, 41, 5) for lon in range(30, 61, 5)]
BUFFER_KM = 200


def sites_hash(sites):
    raw = json.dumps(sites, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def import_workbook(path):
    """Retain typed values, null blanks and one-based source row provenance."""
    import xlrd  # Read-only development dependency, not a viewer requirement.
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_HASH:
        raise ValueError('Table S1 checksum changed; review the new source before import')
    sheet = xlrd.open_workbook(file_contents=raw).sheet_by_index(0)
    if sheet.cell_value(1, 11) != 'CAL C14 BP':
        raise ValueError('Unexpected Table S1 columns')
    fields = {1: 'latitude', 2: 'longitude', 3: 'name', 4: 'source_region',
              5: 'source_country', 6: 'period', 8: 'lab_number', 9: 'uncal_bp',
              10: 'uncal_sd', 11: 'cal_bp', 12: 'cal_sd', 13: 'material'}
    sites = []
    for index in range(2, sheet.nrows):
        if sheet.cell_value(index, 0) != 'SITE':
            continue  # Neither hypothetical centres nor routing waypoints are sites.
        record = {key: sheet.cell_value(index, col) if sheet.cell_value(index, col) != ''
                  else None for col, key in fields.items()}
        record['source_row'] = index + 1
        sites.append(record)
    if len(sites) != 765:
        raise ValueError('Expected 765 SITE rows')
    return {'source': {'citation': 'Pinhasi, Fort and Ammerman (2005), PLoS Biology 3(12):e410, Table S1',
                       'url': SOURCE_URL, 'doi': '10.1371/journal.pbio.0030410.st001',
                       'sha256': SOURCE_HASH, 'licence': 'Creative Commons Attribution, as stated by the publisher',
                       'sheet': 'Sheet1', 'columns': {v: chr(65+k) for k, v in fields.items()},
                       'changes': 'SITE rows only; columns A-N selected, blanks retained as null. Source names and country labels unchanged. No precomputed distances imported.',
                       'dating': 'Reported CAL C14 BP and CAL_SD from Oxcal 2004, per Supporting Text S1; legacy date summaries, not recalibrated probability distributions.'},
            'sites': sites}


def validate_sites(sites):
    seen = set()
    for site in sites:
        row = site['source_row']
        if row in seen:
            raise ValueError('Duplicate source row')
        seen.add(row)
        for key in ('latitude', 'longitude', 'cal_bp', 'cal_sd'):
            value = site[key]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f'Invalid {key} in source row {row}')
        if not (-90 <= site['latitude'] <= 90 and -180 <= site['longitude'] <= 180):
            raise ValueError('Invalid coordinates')
        if site['cal_sd'] < 0 or site['cal_bp'] <= 0:
            raise ValueError('Invalid reported date summary')


def distance(a, b):
    return GEOD.inv(a[0], a[1], b[0], b[1])[2] / 1000


def point(site):
    return site['longitude'], site['latitude']


def block(site):
    return math.floor(site['longitude']/10), math.floor(site['latitude']/10)


def fit_model(training):
    """Choose origin and non-increasing BP/distance fit using training only."""
    best = None
    y = [s['cal_bp'] for s in training]
    ym = mean(y)
    for origin in ORIGINS:
        x = [distance(origin, point(s)) for s in training]
        xm = mean(x)
        variance = sum((v-xm)**2 for v in x)
        slope = min(0, sum((a-xm)*(b-ym) for a, b in zip(x, y, strict=True))/variance) if variance else 0
        intercept = ym-slope*xm
        mse = mean((intercept+slope*a-b)**2 for a, b in zip(x, y, strict=True))
        candidate = (mse, origin, intercept, slope)
        if best is None or candidate < best:
            best = candidate
    return {'origin': list(best[1]), 'intercept_bp': best[2], 'bp_per_km': best[3]}


def metrics(errors):
    return {'n': len(errors), 'mae_years': round(mean(abs(e) for e in errors), 2),
            'rmse_years': round(math.sqrt(mean(e*e for e in errors)), 2),
            'bias_years': round(mean(errors), 2)}


def evaluate(sites):
    validate_sites(sites)
    eligible = [s for s in sites if s['source_region'] != 'Arabia']
    folds, predictions = [], []
    for key in sorted({block(s) for s in eligible}):
        test = [s for s in eligible if block(s) == key]
        training = [s for s in eligible if block(s) != key and
                    all(distance(point(s), point(t)) >= BUFFER_KM for t in test)]
        if len(training) < 3:
            raise ValueError('Insufficient training data after spatial exclusion')
        model = fit_model(training)
        constant = mean(s['cal_bp'] for s in training)
        rows = []
        for site in test:
            prediction = model['intercept_bp'] + model['bp_per_km']*distance(model['origin'], point(site))
            nearest = min(training, key=lambda s: (distance(point(s), point(site)), s['source_row']))
            row = {'source_row': site['source_row'], 'block': list(key),
                   'observed_cal_bp': site['cal_bp'], 'predicted_cal_bp': round(prediction, 4),
                   'nearest_training_row': nearest['source_row'],
                   'errors_years': {'distance': site['cal_bp']-prediction,
                                    'constant': site['cal_bp']-constant,
                                    'nearest': site['cal_bp']-nearest['cal_bp']}}
            rows.append(row)
        folds.append({'block': list(key), 'n_training': len(training), 'n_test': len(test),
                      'model': model, 'metrics': {name: metrics([r['errors_years'][name] for r in rows])
                                                for name in ('distance', 'constant', 'nearest')}})
        predictions.extend(rows)
    return {'protocol': {'version': 1, 'dataset_sha256': SOURCE_HASH,
                         'normalized_sites_sha256': sites_hash(sites), 'spatial_block_degrees': 10,
                         'training_buffer_km': BUFFER_KM, 'distance': 'WGS84 geodesic',
                         'candidate_origins': [list(p) for p in ORIGINS],
                         'selection': 'Training squared-error minimum, nonpositive BP/distance slope; held-out dates unused.',
                         'exclusions': 'Arabia source-region rows excluded, matching the main 735-site study scope; no silent repair of their reported dates.',
                         'error_sign': 'Positive = predicted later than reported CAL BP; differences in years do not require civil year-zero conversion.',
                         'uncertainty': 'CAL_SD retained, not treated as an arrival confidence interval or a calibration distribution.',
                         'use': 'Offline baseline only; no propagation parameter, causal mechanism or default map change.'},
            'n_imported': len(sites), 'n_evaluated': len(predictions), 'n_excluded': len(sites)-len(predictions),
            'pooled': {name: metrics([r['errors_years'][name] for r in predictions])
                       for name in ('distance', 'constant', 'nearest')},
            'macro_mae_years': {name: round(mean(f['metrics'][name]['mae_years'] for f in folds), 2)
                                for name in ('distance', 'constant', 'nearest')},
            'folds': folds, 'predictions': sorted(predictions, key=lambda r: r['source_row'])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--import-xls', type=Path)
    args = parser.parse_args()
    if args.import_xls:
        write_json(DATA, import_workbook(args.import_xls))
    data = json.loads(DATA.read_text(encoding='utf-8'))
    result = evaluate(data['sites'])
    write_json(OUTPUT, result)
    print(json.dumps({k: result[k] for k in ('n_evaluated', 'n_excluded', 'pooled', 'macro_mae_years')}, indent=2))


if __name__ == '__main__':
    main()
