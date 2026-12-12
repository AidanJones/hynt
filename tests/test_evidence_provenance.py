"""Production, shared materials and measured ages must not invent capabilities."""
import copy

import pytest

from pipeline.temporal import day_number
from pipeline.technologies import enrich, load_curated, validate


def test_preindustrial_production_stays_local_and_process_specific():
    data = enrich(validate(load_curated()))
    records = {a['id']: a for a in data['attestations']}
    cast = records['iron-tieshenggou-cast']
    steel = records['iron-akhsiket-crucible']
    assert (cast['date_from'], cast['date_to']) == (-100, 100)
    assert cast['capabilities'] == ['iron-smelting', 'iron-cast-production']
    assert steel['capabilities'] == ['iron-steelmaking', 'iron-crucible-steel']
    assert all(not a['polity_eligible'] for a in (cast, steel))
    for record in (cast, steel):
        coverage = next(c for c in data['coverage'] if c.get('seed') == record['id'])
        assert coverage['effective_from'] == day_number(record['date_to'], 12, 31)
        assert coverage['scope']['kind'] == 'geometry'
    assert not any(t['origin'] in {cast['id'], steel['id']} or t['destination'] == steel['id']
                   for t in data['transmissions'])


def test_merv_reassessment_preserves_earlier_chronology_and_no_ore_smelting():
    data = validate(load_curated())
    record = next(a for a in data['attestations'] if a['id'] == 'iron-merv-crucible')
    assert (record['date_from'], record['date_to']) == (800, 949)
    assert 'rehren-papachristou-2003' in record['sources']
    assert 'rather than the earlier co-fusion proposal' in record['summary']
    assert 'iron-smelting' not in record['capabilities']


def test_maya_volume_links_only_independently_supported_practices():
    data = validate(load_curated())
    members = [a for a in data['attestations'] if a.get('object_id') == 'dresden-maya-codex']
    assert {a['package'] for a in members} == {'mathematics', 'paper', 'writing'}
    assert all((a['date_from'], a['date_to']) == (1300, 1521) and not a['polity_eligible'] for a in members)
    assert next(a for a in members if a['package'] == 'paper')['capabilities'] == ['paper-use']
    assert not any(a['package'] == 'printing' for a in members)


def test_directly_dated_cobs_are_separate_material_dates_not_local_cultivation():
    data = enrich(validate(load_curated()))
    records = {a['id']: a for a in data['attestations']}
    d10, c9 = (records['farming-guila-naquitz-'+square] for square in ('d10', 'c9'))
    assert (d10['date_from'], d10['date_to']) == (-4340, -4220)
    assert (c9['date_from'], c9['date_to']) == (-4355, -4065)
    assert (d10['dating']['uncalibrated_bp'], d10['dating']['uncalibrated_sd']) == (5410, 40)
    assert (c9['dating']['uncalibrated_bp'], c9['dating']['uncalibrated_sd']) == (5420, 60)
    assert d10['dating']['lab_id'] != c9['dating']['lab_id']
    for record in (d10, c9):
        assert record['capabilities'] == ['farming-maize-use'] and not record['polity_eligible']
        assert record['temporal']['precision'] == 'year-range'
        assert not any(c.get('seed') == record['id'] for c in data['coverage'])


@pytest.mark.parametrize('change', ['missing-field', 'unknown-source', 'negative-error', 'nan-age',
                                   'boolean-age', 'wrong-calendar-bounds', 'fractional-year',
                                   'sharpened-date', 'empty-calibration-note', 'unsupported-ranges'])
def test_invalid_radiocarbon_provenance_is_rejected(change):
    data = copy.deepcopy(load_curated())
    record = next(a for a in data['attestations'] if a['id'] == 'farming-guila-naquitz-d10')
    dating = record['dating']
    if change == 'missing-field': del dating['lab_id']
    if change == 'unknown-source': dating['source'] = 'slub-maya-material'
    if change == 'negative-error': dating['uncalibrated_sd'] = -40
    if change == 'nan-age': dating['uncalibrated_bp'] = float('nan')
    if change == 'boolean-age': dating['uncalibrated_bp'] = True
    if change == 'wrong-calendar-bounds': dating['calibrated_from_year'] = -3461
    if change == 'fractional-year': dating['calibrated_from_year'] = -4340.0
    if change == 'sharpened-date': record['date'] = '-004340-06-01'
    if change == 'empty-calibration-note': dating['calibration_note'] = ''
    if change == 'unsupported-ranges': dating['calibrated_ranges'] = [[-4340, -4300], [-4250, -4220]]
    with pytest.raises((ValueError, AssertionError)):
        validate(data)
