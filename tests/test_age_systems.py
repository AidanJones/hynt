"""A calibrated radiocarbon age and an approximate one are not the same claim.

The curated migration records cite four different age systems. Only `cal BP`
is a calibrated radiocarbon age; the others are rounded or luminescence-based
estimates that the 1950 epoch converts to a plotting position but not to a
date. The validator used to treat every one of them as calibrated BP, so an
approximate estimate could be published as though it were an exact age.
"""
import copy
import json
from pathlib import Path

import pytest

from pipeline import migrations
from pipeline.age_systems import BP_EPOCH, KNOWN_SYSTEMS, is_calibrated
from pipeline.chronology import bp_to_civil

ROOT = Path(__file__).resolve().parents[1]
CURATED = json.loads((ROOT / 'pipeline/curated/migrations.json').read_text(encoding='utf-8'))


def record(**age):
    base = {
        'id': 'sample',
        'name': 'Sample',
        'kind': 'site',
        'date_from': -43871,
        'date_to': -41701,
        'date_label': 'label',
        'summary': 'summary',
        'caveat': 'caveat',
        'coordinates': [[0, 0]],
        'sources': ['bacho-kiro'],
    }
    base.update(age)
    if 'source_age' in base:
        cited = base['source_age']
        if 'oldest' in cited and 'youngest' in cited:
            base['date_from'] = bp_to_civil(cited['oldest'])
            base['date_to'] = bp_to_civil(cited['youngest'])
    return base


def dataset(*records):
    return {'records': list(records), 'sources': CURATED['sources']}


def test_only_calibrated_bp_is_treated_as_calibrated():
    assert is_calibrated('cal BP') is True
    assert is_calibrated('approximate years ago') is False
    assert is_calibrated('ka age estimate, including OSL') is False
    assert is_calibrated('approximate age range') is False


def test_an_age_without_a_declared_system_is_refused():
    data = dataset(record(source_age={'oldest': 45820, 'youngest': 43650, 'epoch': 1950}))
    with pytest.raises(ValueError, match='system'):
        migrations.validate(data)


def test_an_unknown_age_system_is_refused():
    data = dataset(record(source_age={
        'oldest': 45820, 'youngest': 43650, 'epoch': 1950, 'system': 'vibes'}))
    with pytest.raises(ValueError, match='system'):
        migrations.validate(data)


def test_an_approximate_age_must_say_that_it_is_approximate():
    data = dataset(record(source_age={
        'oldest': 60000, 'youngest': 50000, 'epoch': 1950, 'system': 'approximate years ago'}))
    with pytest.raises(ValueError, match='approximate'):
        migrations.validate(data)


def test_a_calibrated_age_must_not_claim_to_be_approximate():
    data = dataset(record(source_age={
        'oldest': 45820, 'youngest': 43650, 'epoch': 1950,
        'system': 'cal BP', 'approximate': True}))
    with pytest.raises(ValueError, match='approximate'):
        migrations.validate(data)


def test_a_calibrated_age_must_use_the_bp_epoch():
    data = dataset(record(source_age={
        'oldest': 45820, 'youngest': 43650, 'epoch': 2000,
        'system': 'cal BP'}))
    with pytest.raises(ValueError, match='epoch'):
        migrations.validate(data)


def test_an_approximate_age_keeps_its_plotting_epoch():
    data = dataset(record(source_age={
        'oldest': 60000, 'youngest': 50000, 'epoch': BP_EPOCH,
        'system': 'approximate years ago', 'approximate': True}))
    migrations.validate(data)


def test_a_calibrated_age_is_published_as_calibrated():
    data = dataset(record(source_age={
        'oldest': 45820, 'youngest': 43650, 'epoch': BP_EPOCH, 'system': 'cal BP'}))
    enriched = migrations.enrich(migrations.validate(data))
    assert enriched['records'][0]['age_calibrated'] is True


def test_an_approximate_age_is_published_as_not_calibrated():
    data = dataset(record(source_age={
        'oldest': 60000, 'youngest': 50000, 'epoch': BP_EPOCH,
        'system': 'approximate years ago', 'approximate': True}))
    enriched = migrations.enrich(migrations.validate(data))
    assert enriched['records'][0]['age_calibrated'] is False


def test_a_record_without_an_age_is_published_without_the_flag():
    data = dataset(record())
    enriched = migrations.enrich(migrations.validate(data))
    assert 'age_calibrated' not in enriched['records'][0]


def test_enriching_does_not_change_the_input():
    data = dataset(record(source_age={
        'oldest': 45820, 'youngest': 43650, 'epoch': BP_EPOCH, 'system': 'cal BP'}))
    original = copy.deepcopy(data)
    migrations.enrich(migrations.validate(data))
    assert data == original, 'validation and enrichment must not mutate their input'


def test_every_shipped_record_declares_a_known_age_system():
    for entry in CURATED['records']:
        age = entry.get('source_age')
        if age is None:
            continue
        assert age.get('system') in KNOWN_SYSTEMS, entry['id']
        assert age.get('epoch') == BP_EPOCH, entry['id']
        assert age['oldest'] >= age['youngest'], entry['id']
        if is_calibrated(age['system']):
            assert not age.get('approximate'), entry['id']
        else:
            assert age.get('approximate') is True, entry['id']
