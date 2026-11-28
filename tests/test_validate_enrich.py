"""Checking the curated evidence and deriving from it are two different jobs.

`validate()` used to change what it was checking: it stamped a schema version
onto the data and attached the derived temporal envelope to every record. A
caller could not tell what had been checked from what had been derived, and
the same records were re-validated and re-derived several times per build.
"""
import copy
import json
from pathlib import Path

from pipeline import events, technologies

ROOT = Path(__file__).resolve().parents[1]


def curated_events():
    return json.loads((ROOT / 'pipeline/curated/events.json').read_text(encoding='utf-8'))


def test_validating_the_technologies_changes_nothing():
    data = technologies.load_curated()
    before = copy.deepcopy(data)
    technologies.validate(data)
    assert data == before, 'validation must not change the evidence it checks'


def test_validating_the_events_changes_nothing():
    data = curated_events()
    before = copy.deepcopy(data)
    events.validate(data)
    assert data == before, 'validation must not change the evidence it checks'


def test_the_temporal_envelope_is_derived_not_validated():
    data = technologies.load_curated()
    technologies.validate(data)
    assert 'temporal' not in data['attestations'][0]


def test_enrichment_attaches_the_temporal_envelope():
    data = technologies.enrich(technologies.validate(technologies.load_curated()))
    envelope = data['attestations'][0]['temporal']
    assert envelope['precision'] in ('day', 'month', 'year', 'year-range')


def test_enrichment_leaves_the_input_alone():
    data = technologies.load_curated()
    technologies.enrich(data)
    assert 'temporal' not in data['attestations'][0]


def test_enriching_the_events_attaches_the_temporal_envelope():
    data = events.enrich(events.validate(curated_events()))
    assert 'temporal' in data['events'][0]
    assert 'temporal' in data['campaigns'][0]['waypoints'][0]


def test_the_published_technologies_are_the_enriched_evidence():
    published = json.loads((ROOT / 'atlas/data/technologies.json').read_text(encoding='utf-8'))
    assert published == technologies.enrich(technologies.validate(technologies.load_curated()))


def test_the_published_events_are_the_enriched_evidence():
    published = json.loads((ROOT / 'atlas/data/events.json').read_text(encoding='utf-8'))
    assert published == events.enrich(events.validate(curated_events()))


def test_the_published_events_keep_their_schema_version():
    published = json.loads((ROOT / 'atlas/data/events.json').read_text(encoding='utf-8'))
    assert published['schema_version'] == 2
