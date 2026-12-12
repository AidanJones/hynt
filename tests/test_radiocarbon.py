"""Analytic distributions and multimodal fixtures, independent of the real curve."""
import copy
import json
import math

import pytest

from pipeline.radiocarbon import (CURVE_SHA256, REPORT, calibrate, code_hash,
                                  highest_density_ranges, load_curve)
from pipeline.technologies import load_curated, validate


def test_linear_curve_matches_known_gaussian_with_combined_variance():
    years, weights = calibrate(1000, 40, [(0, 0, 30), (2000, 2000, 30)])
    assert math.fsum(weights) == pytest.approx(1)
    peak = weights[1000]
    assert weights[1050]/peak == pytest.approx(math.exp(-0.5))  # sqrt(40²+30²)=50
    assert weights[950] == weights[1050]
    ranges, mass = highest_density_ranges(years, weights)
    assert len(ranges) == 1 and mass >= 0.954
    # 1000 cal BP is 950 CE; an approximately two-sigma set is 850-1050 CE.
    assert abs(ranges[0]['from_year']-850) <= 1
    assert abs(ranges[0]['to_year']-1050) <= 1


def test_nonmonotonic_curve_preserves_two_modes_and_excludes_the_gap():
    years, weights = calibrate(50, 3, [(0, 0, 1), (100, 100, 1), (200, 0, 1)])
    ranges, mass = highest_density_ranges(years, weights)
    assert len(ranges) == 2 and mass >= 0.954
    assert ranges[0]['to_year'] < ranges[1]['from_year']
    assert ranges[0]['probability'] == pytest.approx(ranges[1]['probability'])


def test_hpd_ties_are_not_arbitrarily_assigned_to_one_mode():
    ranges, mass = highest_density_ranges([0, 1, 2, 3, 4], [0, .5, 0, .5, 0], .4)
    assert len(ranges) == 2 and mass == 1


def test_calendar_conversion_skips_civil_year_zero():
    ranges, _ = highest_density_ranges([1948, 1949, 1950, 1951, 1952], [0, .35, .3, .35, 0])
    assert [(r['from_year'], r['to_year']) for r in ranges] == [(-2, 1)]


@pytest.mark.parametrize('age,sd', [(0, 20), (100, -1), (True, 20), (100, float('nan'))])
def test_invalid_measurements_fail(age, sd):
    with pytest.raises(ValueError):
        calibrate(age, sd, [(0, 0, 1), (2000, 2000, 1)])


def test_curve_edges_and_bad_grids_cannot_silently_truncate_results():
    years, weights = calibrate(1, 20, [(0, 0, 1), (2000, 2000, 1)])
    with pytest.raises(ValueError, match='boundary'):
        highest_density_ranges(years, weights)
    with pytest.raises(ValueError, match='curve knots'):
        calibrate(100, 20, [(0, 0, 1), (0, 100, 1)])
    with pytest.raises(ValueError, match='normalized'):
        highest_density_ranges([0, 1, 2], [0, .5, 0])


def test_checksum_changed_curve_is_rejected_before_calculation(tmp_path):
    path = tmp_path/'curve.14c'
    path.write_text('0,199,11\n', encoding='utf-8')
    with pytest.raises(ValueError, match='checksum changed'):
        load_curve(path)


def test_committed_comparisons_preserve_published_dates_and_provenance():
    data = validate(load_curated())
    report = json.loads(REPORT.read_text(encoding='utf-8'))
    for row in report['results']:
        record = next(a for a in data['attestations'] if a['id'] == row['attestation'])
        result = record['dating']['comparisons'][0]
        assert result == row['comparison']
        assert result['curve_sha256'] == CURVE_SHA256
        assert result['code_sha256'] == code_hash()
        assert result['input_age_bp'] == row['uncalibrated_bp'] == record['dating']['uncalibrated_bp']
        assert result['input_sd'] == row['uncalibrated_sd'] == record['dating']['uncalibrated_sd']
        assert [record['date_from'], record['date_to']] == row['published_range']
        assert len(result['ranges']) > 1
        assert sum(r['probability'] for r in result['ranges']) == pytest.approx(result['achieved_probability'])


@pytest.mark.parametrize('change', ['overlap', 'unordered', 'year-zero', 'wrong-mass', 'negative-mass',
                                   'boolean-mass', 'missing-source', 'missing-hash', 'method', 'duplicate',
                                   'stale-age', 'stale-error'])
def test_invalid_disjoint_comparisons_fail_before_publication(change):
    data = copy.deepcopy(load_curated())
    record = next(a for a in data['attestations'] if a['id'] == 'farming-guila-naquitz-d10')
    result = record['dating']['comparisons'][0]
    if change == 'overlap': result['ranges'][1]['from_year'] = result['ranges'][0]['to_year']
    if change == 'unordered': result['ranges'].reverse()
    if change == 'year-zero': result['ranges'][0]['to_year'] = 0
    if change == 'wrong-mass': result['achieved_probability'] = .99
    if change == 'negative-mass': result['ranges'][0]['probability'] = -.1
    if change == 'boolean-mass': result['ranges'][0]['probability'] = True
    if change == 'missing-source': result['curve_source'] = 'slub-maya-material'
    if change == 'missing-hash': del result['curve_sha256']
    if change == 'method': result['method'] = 'subtract-1950'
    if change == 'duplicate': record['dating']['comparisons'].append(copy.deepcopy(result))
    if change == 'stale-age': record['dating']['uncalibrated_bp'] += 1
    if change == 'stale-error': record['dating']['uncalibrated_sd'] += 1
    with pytest.raises((ValueError, AssertionError)):
        validate(data)
