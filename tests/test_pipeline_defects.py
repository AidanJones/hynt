"""The pipeline must fail loudly rather than quietly publish stale numbers.

Four silent-failure modes were open in the build: a missing cached archive
raised a bare `FileNotFoundError`; the archive was read and hashed twice; the
identity refresh patched the entity count into `build-report.md` with a regex
that could match nothing; and the review ledger was published without ever
comparing its revision to the packed data. These tests pin each one down.
"""
import hashlib
import json

import pytest

from pipeline import build, ranking, reconcile, review_pack, spread


def test_a_missing_archive_says_how_to_get_one(tmp_path):
    missing = tmp_path / 'cliopatria.geojson.zip'
    with pytest.raises(FileNotFoundError) as error:
        build.cached_archive(missing)
    message = str(error.value)
    assert '--offline' in message, message
    assert missing.name in message, message


def test_the_archive_is_read_once_and_verified(tmp_path, monkeypatch):
    archive = tmp_path / 'cliopatria.geojson.zip'
    archive.write_bytes(b'archive bytes')
    monkeypatch.setattr(build, 'ARCHIVE_SHA', hashlib.sha256(b'archive bytes').hexdigest())
    assert build.cached_archive(archive) == b'archive bytes'


def test_an_archive_that_does_not_match_the_pin_is_refused(tmp_path, monkeypatch):
    archive = tmp_path / 'cliopatria.geojson.zip'
    archive.write_bytes(b'something else')
    monkeypatch.setattr(build, 'ARCHIVE_SHA', hashlib.sha256(b'archive bytes').hexdigest())
    with pytest.raises(ValueError, match='SHA-256'):
        build.cached_archive(archive)


def test_the_quarantine_is_written_before_the_features_are_validated(tmp_path):
    original = {'features': [
        {'properties': {'Type': 'POLITY', 'FromYear': 0, 'ToYear': 10}},
        {'properties': {'Type': 'ARTEFACT'}},
    ]}
    quarantine = tmp_path / 'quarantine.json'
    features, excluded, quarantined, decisions = build.collect_features(original, quarantine)
    assert quarantine.exists(), 'the quarantine must not wait for the whole build to succeed'
    assert len(quarantined) == 1
    assert excluded['ARTEFACT'] == 1


REPORT = 'Cliopatria: 1000 input records; 12 polity shapes; 34 entity keys.\n'


def test_the_entity_count_in_the_build_report_is_replaced():
    updated = reconcile.patch_entity_count(REPORT, 7)
    assert '12 polity shapes; 7 entity keys.' in updated


def test_a_build_report_without_the_count_is_not_published():
    with pytest.raises(ValueError, match='entity'):
        reconcile.patch_entity_count('Nothing to see here.\n', 7)


def test_a_ledger_from_another_revision_is_refused():
    with pytest.raises(ValueError, match='revision'):
        review_pack.check_revision({'polity_revision': 'abc'}, {'revision': 'def'})


def test_a_ledger_from_the_same_revision_is_accepted():
    assert review_pack.check_revision({'polity_revision': 'abc'}, {'revision': 'abc'})


def test_a_ledger_without_a_revision_is_not_published():
    with pytest.raises(ValueError, match='revision'):
        review_pack.check_revision({}, {'revision': 'abc'})


def test_a_package_with_no_claims_is_published_instead_of_crashing():
    entry = spread.package_entry({'id': 'empty'}, [], b'{}')
    assert entry['claims'] == 0
    assert entry['from_day'] is None, 'a package with no claims has no first date'


def test_a_package_with_claims_records_its_first_date():
    entry = spread.package_entry({'id': 'writing'},
                                  [{'effective_from': 100}, {'effective_from': 40}], b'{}')
    assert entry['claims'] == 2
    assert entry['from_day'] == 40


def feature(feature_id, entity, name, year_from, year_to, ring):
    return {
        'type': 'Feature',
        'id': feature_id,
        'properties': {
            'id': feature_id, 'entity': entity, 'name': name,
            'from': year_from, 'to': year_to,
        },
        'geometry': {'type': 'Polygon', 'coordinates': [ring]},
    }


def test_an_entity_whose_footprint_rounds_to_zero_is_still_ranked():
    tiny = feature('p:1', 'Q1', 'Tiny', 100, 200,
                   [[0.0, 0.0], [0.001, 0.0], [0.001, 0.001], [0.0, 0.001], [0.0, 0.0]])
    result = ranking.derive([tiny])
    assert '0' in result['history'], 'a zero-area entity must keep its history rows'
    assert result['history']['0'][0][2] == 0
    assert result['snapshots'][0][2] == [[0, 0]], 'a zero-area entity must still be ranked'


def test_an_entity_leaves_the_ranking_once_its_last_shape_is_gone():
    tiny = feature('p:1', 'Q1', 'Tiny', 100, 200,
                   [[0.0, 0.0], [0.001, 0.0], [0.001, 0.001], [0.0, 0.001], [0.0, 0.0]])
    result = ranking.derive([tiny])
    assert result['history']['0'][0][1] == 200, 'the entity must not outlive its shape'


def test_an_invalid_source_date_is_reported_as_an_invalid_source_date():
    record = {
        'type': 'Feature',
        'properties': {'Type': 'POLITY', 'Name': 'Bad', 'FromYear': 0, 'ToYear': 10,
                       'Area': 1.0, 'Wikidata': '', 'Wikipedia': ''},
        'geometry': {'type': 'Polygon', 'coordinates': [[[0, 0], [1, 0], [1, 1], [0, 0]]]},
    }
    with pytest.raises(build.InvalidSourceDate):
        build.normalize(record, 0)


def test_a_reversed_source_range_is_reported_as_an_invalid_source_date():
    record = {
        'type': 'Feature',
        'properties': {'Type': 'POLITY', 'Name': 'Bad', 'FromYear': 500, 'ToYear': 100,
                       'Area': 1.0, 'Wikidata': '', 'Wikipedia': ''},
        'geometry': {'type': 'Polygon', 'coordinates': [[[0, 0], [1, 0], [1, 1], [0, 0]]]},
    }
    with pytest.raises(build.InvalidSourceDate):
        build.normalize(record, 0)


def test_an_invalid_source_date_is_quarantined_rather_than_raised(tmp_path):
    original = {'features': [
        {'properties': {'Type': 'POLITY', 'Name': 'Bad', 'FromYear': 0, 'ToYear': 10}},
        {'properties': {'Type': 'POLITY', 'Name': 'Reversed', 'FromYear': 500, 'ToYear': 100}},
    ]}
    quarantine = tmp_path / 'quarantine.json'
    features, excluded, quarantined, decisions = build.collect_features(original, quarantine)
    assert len(quarantined) == 2, 'both invalid ranges must be quarantined'
    assert not features
    assert all(r['reason'] == 'Invalid or ambiguous civil-year range' for r in quarantined)


def pinned_archive(tmp_path, monkeypatch):
    """Write a one-member GeoJSON archive and point the build at it."""
    import io
    import zipfile
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as archive:
        archive.writestr('cliopatria.geojson', json.dumps({'features': []}))
    data = buffer.getvalue()
    path = tmp_path / 'cliopatria.geojson.zip'
    path.write_bytes(data)
    monkeypatch.setattr(build, 'ARCHIVE_SHA', hashlib.sha256(data).hexdigest())
    return path


def test_the_pinned_archive_can_be_read_from_the_cache(tmp_path, monkeypatch):
    path = pinned_archive(tmp_path, monkeypatch)
    assert build.read_source(build.cached_archive(path)) == {'features': []}


def test_the_archive_is_fetched_only_when_the_build_may_reach_the_network(tmp_path, monkeypatch):
    pinned_archive(tmp_path, monkeypatch)
    monkeypatch.setattr(build, 'RAW', tmp_path)
    fetched = []
    monkeypatch.setattr(build, 'fetch', lambda url, target: fetched.append(url))
    build.fetch_archive(offline=True)
    assert fetched == [], 'an offline build must not fetch anything'
    build.fetch_archive(offline=False)
    assert fetched, 'an online build must fetch the pinned archive'


