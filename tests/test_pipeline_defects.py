"""The pipeline must fail loudly rather than quietly publish stale numbers.

Four silent-failure modes were open in the build: a missing cached archive
raised a bare `FileNotFoundError`; the archive was read and hashed twice; the
identity refresh patched the entity count into `build-report.md` with a regex
that could match nothing; and the review ledger was published without ever
comparing its revision to the packed data. These tests pin each one down.
"""
import hashlib

import pytest

from pipeline import build, reconcile, review_pack, spread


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
