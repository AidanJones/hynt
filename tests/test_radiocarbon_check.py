# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional-software checks use fixtures/committed results in ordinary CI."""
import json

import pytest

from pipeline.chronology import bp_to_civil
from pipeline.radiocarbon import CURVE_SHA256, code_hash
from pipeline.radiocarbon_check import (REPORT, SOURCE_HASHES, WHEEL_SHA256, adapter_hash,
                                       checked_environment, distribution_metrics, pinned_versions)
from pipeline.technologies import load_curated


def test_alignment_counts_missing_calendar_years_instead_of_hiding_them():
    metrics, aligned = distribution_metrics([0, 1, 2], [.25, .5, .25], [(1, 1)])
    assert metrics == {'total_variation': .5, 'max_probability_difference': .5,
                       'reference_mass_outside_independent_support': .5}
    assert aligned == {1: 1}


def test_probability_comparison_matches_by_year_not_row_position():
    metrics, _ = distribution_metrics([0, 1, 2], [.25, .5, .25], [(2, .25), (0, .25), (1, .5)])
    assert metrics['total_variation'] == 0


@pytest.mark.parametrize('pairs', [[(1, .5)], [(1, 1), (1, 0)], [(3, 1)], [(True, 1)],
                                  [(1, -1)], [(1, float('nan'))], [(1, True)]])
def test_bad_independent_distributions_fail(pairs):
    with pytest.raises(ValueError):
        distribution_metrics([0, 1, 2], [.25, .5, .25], pairs)


def test_missing_optional_install_has_a_useful_error(monkeypatch):
    import pipeline.radiocarbon_check as check

    def missing(_):
        raise check.metadata.PackageNotFoundError('iosacal')
    monkeypatch.setattr(check.metadata, 'version', missing)
    with pytest.raises(ValueError, match='requirements-calibration-check.txt'):
        checked_environment()


def test_version_and_source_drift_are_rejected(monkeypatch, tmp_path):
    import pipeline.radiocarbon_check as check
    expected = pinned_versions()
    monkeypatch.setattr(check.metadata, 'version', lambda name: '0.8.0' if name == 'iosacal' else expected[name])
    with pytest.raises(ValueError, match='expected 0.7.0'):
        checked_environment()
    monkeypatch.setattr(check.metadata, 'version', lambda name: expected[name])
    changed = tmp_path/'core.py'
    changed.write_text('a changed external implementation', encoding='utf-8')

    class Distribution:
        def locate_file(self, _):
            return changed
    monkeypatch.setattr(check.metadata, 'distribution', lambda _: Distribution())
    with pytest.raises(ValueError, match='differs from the reviewed'):
        checked_environment()


def test_saved_check_has_current_inputs_code_and_external_provenance():
    report = json.loads(REPORT.read_text(encoding='utf-8'))
    records = {a['id']: a for a in load_curated()['attestations']}
    assert report['passed']
    assert report['software']['version'] == '0.7.0'
    assert report['software']['wheel_sha256'] == WHEEL_SHA256
    assert report['software']['source_sha256'] == SOURCE_HASHES
    assert report['software']['dependencies'] == pinned_versions()
    assert report['curve_sha256'] == CURVE_SHA256
    assert report['atlas_code_sha256'] == code_hash()
    assert report['adapter_code_sha256'] == adapter_hash()
    assert len(report['results']) == 2
    for row in report['results']:
        record = records[row['attestation']]
        assert row['lab_id'] == record['dating']['lab_id']
        assert row['input_age_bp'] == record['dating']['uncalibrated_bp']
        assert row['input_sd'] == record['dating']['uncalibrated_sd']
        assert row['mapped_range'] == [record['date_from'], record['date_to']]
        assert row['atlas_ranges'] == record['dating']['comparisons'][0]['ranges']


def test_wide_cutoff_independent_density_agrees_but_native_hpd_boundary_differs():
    report = json.loads(REPORT.read_text(encoding='utf-8'))
    for row in report['results']:
        assert [r['cutoff_lab_sigmas'] for r in row['scenarios']] == [5, 8, 12]
        default, wider, widest = row['scenarios']
        assert default['density_metrics']['total_variation'] < 2e-6
        assert wider['density_metrics']['total_variation'] < 1e-11
        assert widest['density_metrics']['total_variation'] < 1e-12
        assert widest['aligned_selection_matches_atlas']
        assert row['atlas_retained_probability'] >= .954
        assert widest['native_retained_probability'] < .954
        assert not widest['iosacal_only_selected_cal_bp']
        assert len(widest['atlas_only_selected_cal_bp']) == 1
        for interval in widest['native_hpd_ranges']:
            assert interval['from_year'] == bp_to_civil(interval['oldest_cal_bp'])
            assert interval['to_year'] == bp_to_civil(interval['youngest_cal_bp'])
