"""Do not turn arrival evidence, stock reports or closures into timeless ability."""
import copy
import json
from collections import defaultdict
from pathlib import Path

import pytest

from pipeline.activity import activity_window
from pipeline.production import build, observations
from pipeline.technologies import enrich, load_curated, validate
from pipeline.temporal import day_number, year_bounds

ROOT = Path(__file__).resolve().parents[1]


def test_legacy_route_ends_after_its_last_documented_day_and_does_not_move_arrival():
    data = enrich(validate(load_curated()))
    record = next(a for a in data['attestations'] if a['id'] == 'iron-port-talbot-legacy')
    assert record['date_from'] == record['date_to'] == 1953
    assert record['activity']['valid_to'] == day_number(2024, 10, 1)
    assert record['activity']['effective_from'] == day_number(1953)
    assert record['activity']['end_reason'] == 'ceased'
    assert 'iron-steelmaking' in record['capabilities']
    assert 'iron-bessemer' not in record['capabilities']
    assert not record['polity_eligible']


@pytest.mark.parametrize('change', ['unknown-source', 'reversed', 'year-zero', 'mismatched-parts',
                                   'invalid-day', 'snapshot-closure', 'missing-note', 'noninteger-day'])
def test_activity_needs_valid_sourced_boundaries_and_does_not_invent_closure(change):
    activity = {'from_year': 2024, 'through_year': 2024, 'kind': 'snapshot',
                'sources': ['source'], 'note': 'Annual output, not daily operation.'}
    if change == 'unknown-source': activity['sources'] = ['missing']
    if change == 'reversed': activity['from_year'] = 2025
    if change == 'year-zero': activity['from_year'] = 0
    if change == 'mismatched-parts': activity['start_parts'] = {'year': 2023, 'month': 1, 'day': 1}
    if change == 'invalid-day': activity['end_parts'] = {'year': 2024, 'month': 2, 'day': 30}
    if change == 'snapshot-closure': activity['end_reason'] = 'ceased'
    if change == 'missing-note': activity['note'] = ''
    if change == 'noninteger-day': activity['end_parts'] = {'year': 2024, 'month': 1, 'day': True}
    with pytest.raises((ValueError, AssertionError)):
        activity_window(activity, {'source'})


def test_country_snapshots_preserve_species_and_expire_without_proving_cessation():
    data = enrich(validate(load_curated()))
    record = next(c for c in data['coverage'] if c['scope'].get('code') == 'NZL' and c['package']=='farming' and c.get('activity',{}).get('through_year')==2024)
    assert {'farming-potatoes', 'farming-cattle', 'farming-sheep', 'farming-chickens'} <= set(record['capabilities'])
    assert 'farming-african-rice' not in record['capabilities']
    assert record['activity']['valid_to'] == year_bounds(2024)[1]
    assert 'end_reason' not in record['activity']
    assert record['through_year'] == 2026  # Historical presence remains separate.
    assert record['scope'] == {'kind': 'modern-country', 'code': 'NZL'}
    uk = next(c for c in data['coverage'] if c['scope'].get('code') == 'GBR' and c['package']=='iron')
    assert uk['capabilities'] == ['iron-steelmaking']


def test_all_positive_country_capabilities_are_derived_from_reviewed_values():
    curated = ROOT/'pipeline/curated'
    snapshot = json.loads((curated/'production-observations.json').read_text(encoding='utf-8'))
    scopes = json.loads((curated/'production-country-scopes.json').read_text(encoding='utf-8'))['countries']
    definitions = json.loads((curated/'technology-capabilities.json').read_text(encoding='utf-8'))['definitions']
    result, skipped = build(snapshot, scopes, definitions)
    expected = defaultdict(set)
    for row in observations(snapshot):
        if row['value'] > 0 and row['country'] in scopes:
            expected[row['country'], row['package'], row['year']].add(row['capability'])
    covered=set()
    for record in result['coverage']:
        key = record['scope']['code'], record['package'], record['from_year']
        defs = {d['id']: d for d in definitions[record['package']]}
        caps = set(expected[key])
        for cap in list(caps):
            while defs[cap].get('parent'):
                cap = defs[cap]['parent']; caps.add(cap)
        assert set(record['capabilities']) == caps
        for year in range(record['activity']['from_year'],record['activity']['through_year']+1):
            current=(key[0],key[1],year)
            assert current not in covered
            covered.add(current)
            assert expected[current] == expected[key]
    assert covered == set(expected)
    assert skipped  # Small territories and country-index gaps are reported, never silently filled.
    # A zero value must not be presented as positive presence or permanent loss.
    test = copy.deepcopy(snapshot)
    for series in test['series']:
        for values in series['values'].values():
            for row in values: row[1] = 0
    assert build(test, scopes, definitions)[0]['coverage'] == []


def test_independent_rice_and_paper_use_do_not_inherit_unrelated_capabilities():
    data = validate(load_curated())
    records = {a['id']: a for a in data['attestations']}
    assert 'farming-african-rice' in records['farming-rice-african']['capabilities']
    assert 'farming-african-rice' not in records['farming-rice-shangshan']['capabilities']
    assert records['paper-hyakumanto']['capabilities'] == ['paper-use']
    assert records['printing-hyakumanto']['capabilities'] == ['printing-impressed-text']
    assert not any(t['origin'] == 'farming-rice-shangshan' and t['destination'] == 'farming-rice-african'
                   for t in data['transmissions'])


def test_missing_and_zero_years_break_activity_without_erasing_history():
    snapshot = {'sources': {'source': {}}, 'series': [{
        'package': 'farming', 'capability': 'potato', 'source': 'source', 'unit': 'tonnes',
        'values': {'AAA': [[2020, 1], [2022, 0], [2023, 2]]}}]}
    definitions = {'farming': [{'id': 'potato', 'name': 'Potatoes'}]}
    rows, skipped = build(snapshot, {'AAA': {'name': 'Test country'}}, definitions)
    assert not skipped
    assert [(c['activity']['from_year'], c['activity']['through_year']) for c in rows['coverage']] == [(2020, 2020), (2023, 2023)]
    assert all(c['through_year'] == 2026 and 'end_reason' not in c['activity'] for c in rows['coverage'])


def test_compressed_published_records_hydrate_losslessly_and_verify_their_hash(tmp_path):
    from pipeline.technologies import read_published
    path = ROOT/'atlas/data/technologies.json'
    core = json.loads(path.read_text(encoding='utf-8'))
    local = tmp_path/'technologies.json'
    local.write_bytes(path.read_bytes())
    for key in ('regional_snapshot','production_snapshot'):
        name = core[key]['url'].removeprefix('data/')
        packed = (path.parent/name).read_bytes()
        (tmp_path/name).write_bytes(packed)
    assert read_published(local) == enrich(validate(load_curated()))
    (tmp_path/name).write_bytes(packed+b'changed')
    with pytest.raises(ValueError, match='checksum'):
        read_published(local)


def test_pinned_import_rejects_source_changes_and_preserves_missing_years(tmp_path):
    import hashlib
    from pipeline.production_import import rebuild
    raw = b'Entity,Code,Year,Potatoes\nTest,AAA,1961,1\nTest,AAA,1963,0\n'
    meta = b'{}'
    (tmp_path/'crop.csv').write_bytes(raw)
    (tmp_path/'crop.metadata.json').write_bytes(meta)
    snapshot = {'raw_inputs': {'crop': {'sha256': hashlib.sha256(raw).hexdigest(),
                                      'metadata_sha256': hashlib.sha256(meta).hexdigest()}},
                'series': [{'raw_input': 'crop', 'column': 'Potatoes', 'values': {}}]}
    result = rebuild(snapshot, tmp_path)
    assert result['series'][0]['values'] == {'AAA': [[1961, 1], [1963, 0]]}
    assert snapshot['series'][0]['values'] == {}
    (tmp_path/'crop.csv').write_bytes(raw+b'changed')
    with pytest.raises(ValueError, match='review'):
        rebuild(snapshot, tmp_path)


def test_a_tiny_island_outside_the_land_mask_keeps_its_location_without_inventing_a_cell():
    import gzip
    root = ROOT/'atlas'
    index = json.loads((root/'data/technology-regions.json').read_text(encoding='utf-8'))
    targets = json.loads(gzip.decompress((root/index['cell_sets']['url']).read_bytes()))
    part = next(p for p in index['packages'] if p['id'] == 'farming')
    claims = json.loads(gzip.decompress((root/part['url']).read_bytes()))['claims']
    claim = next(c for c in claims if c['id'] == 'evidence:farming-stock-la-gomera')
    assert claim['coordinates'] == [-17.11, 28.09]
    assert claim['grid_status'] == 'outside-land-mask'
    assert targets[claim['target']] == []
