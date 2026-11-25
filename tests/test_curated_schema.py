"""Every curated file has to be checked before the pipeline trusts it.

Three curated files were read with no schema validation at all: the entity
crosswalk, the identity review and the review notes. A typo in one of them
would have been applied silently — a crosswalk entry with no reason, a review
decision citing a source article that no record matches, a note about an
entity that does not exist.
"""
import copy
import json
from pathlib import Path

import pytest

from pipeline import curated_schema

ROOT = Path(__file__).resolve().parents[1]
CURATED = ROOT / 'pipeline' / 'curated'

CROSSWALK = json.loads((CURATED / 'entity-crosswalk.json').read_text(encoding='utf-8'))
IDENTITY_REVIEW = json.loads((CURATED / 'identity-review.json').read_text(encoding='utf-8'))
REVIEW_NOTES = json.loads((CURATED / 'review-notes.json').read_text(encoding='utf-8'))


def test_a_source_needs_a_title_an_author_an_https_url_and_a_locator():
    with pytest.raises(ValueError, match='title'):
        curated_schema.validate_sources({'s': {'author': 'a', 'url': 'https://example.org/x', 'locator': 'l'}})
    with pytest.raises(ValueError, match='author'):
        curated_schema.validate_sources({'s': {'title': 't', 'url': 'https://example.org/x', 'locator': 'l'}})
    with pytest.raises(ValueError, match='locator'):
        curated_schema.validate_sources({'s': {'title': 't', 'author': 'a', 'url': 'https://example.org/x'}})
    with pytest.raises(ValueError, match='https'):
        curated_schema.validate_sources({'s': {'title': 't', 'author': 'a', 'url': 'http://example.org/x', 'locator': 'l'}})


def test_a_source_without_an_https_url_is_refused():
    with pytest.raises(ValueError, match='https'):
        curated_schema.validate_sources({'s': {'title': 't', 'author': 'a', 'url': 'example.org', 'locator': 'l'}})


def test_a_good_source_passes():
    curated_schema.validate_sources({'s': {'title': 't', 'author': 'a', 'url': 'https://example.org/x', 'locator': 'l'}})


def test_civil_years_must_be_non_zero_integers():
    with pytest.raises(ValueError, match='non-zero integer'):
        curated_schema.validate_civil_years({'from': 0, 'to': 10}, ('from', 'to'), 'record')
    with pytest.raises(ValueError, match='non-zero integer'):
        curated_schema.validate_civil_years({'from': 1.5, 'to': 10}, ('from', 'to'), 'record')


def test_civil_years_must_be_increasing_when_the_record_says_so():
    with pytest.raises(ValueError, match='increasing'):
        curated_schema.validate_civil_years({'from': 10, 'to': 10}, ('from', 'to'), 'record', increasing=True)


def test_civil_years_may_be_equal_when_the_record_allows_a_single_year():
    curated_schema.validate_civil_years({'from': 10, 'to': 10}, ('from', 'to'), 'record', increasing=False)


def test_civil_years_must_be_inside_the_range():
    with pytest.raises(ValueError, match='out of bounds'):
        curated_schema.validate_civil_years({'from': -10000, 'to': 3000}, ('from', 'to'), 'record', bounds=(-10000, 2026))


def test_the_crosswalk_needs_a_reason_for_every_decision():
    data = copy.deepcopy(CROSSWALK)
    data[0].pop('reason')
    with pytest.raises(ValueError, match='reason'):
        curated_schema.validate_crosswalk(data)


def test_the_crosswalk_needs_a_source_for_every_decision():
    data = copy.deepcopy(CROSSWALK)
    data[0]['source'] = ''
    with pytest.raises(ValueError, match='source'):
        curated_schema.validate_crosswalk(data)


def test_the_crosswalk_must_not_repeat_a_decision():
    data = copy.deepcopy(CROSSWALK)
    data.append(copy.deepcopy(data[0]))
    with pytest.raises(ValueError, match='Duplicate'):
        curated_schema.validate_crosswalk(data)


def test_the_crosswalk_decisions_must_name_an_entity():
    data = copy.deepcopy(CROSSWALK)
    data[0]['entity'] = ''
    with pytest.raises(ValueError, match='entity'):
        curated_schema.validate_crosswalk(data)


def test_the_identity_review_needs_a_decision_and_a_reason():
    data = copy.deepcopy(IDENTITY_REVIEW)
    data['decisions'][0]['decision'] = ''
    with pytest.raises(ValueError, match='decision'):
        curated_schema.validate_identity_review(data)
    data = copy.deepcopy(IDENTITY_REVIEW)
    data['decisions'][0]['reason'] = ''
    with pytest.raises(ValueError, match='reason'):
        curated_schema.validate_identity_review(data)


def test_the_identity_review_decisions_must_be_known():
    data = copy.deepcopy(IDENTITY_REVIEW)
    data['decisions'][0]['decision'] = 'invented'
    with pytest.raises(ValueError, match='decision'):
        curated_schema.validate_identity_review(data)


def test_the_identity_review_must_not_repeat_a_selector():
    data = copy.deepcopy(IDENTITY_REVIEW)
    data['decisions'].append(copy.deepcopy(data['decisions'][0]))
    with pytest.raises(ValueError, match='Duplicate'):
        curated_schema.validate_identity_review(data)


def test_a_review_note_needs_a_text_and_a_citation():
    data = copy.deepcopy(REVIEW_NOTES)
    data[0]['text'] = ''
    with pytest.raises(ValueError, match='text'):
        curated_schema.validate_review_notes(data)
    data = copy.deepcopy(REVIEW_NOTES)
    data[0]['sources'] = []
    with pytest.raises(ValueError, match='source'):
        curated_schema.validate_review_notes(data)


def test_a_review_note_needs_a_civil_year_range():
    data = copy.deepcopy(REVIEW_NOTES)
    data[0]['to'] = data[0]['from'] - 1
    with pytest.raises(ValueError, match='increasing'):
        curated_schema.validate_review_notes(data)


def test_a_review_note_cites_a_source_with_a_title_and_an_https_url():
    data = copy.deepcopy(REVIEW_NOTES)
    data[0]['sources'][0]['url'] = 'http://example.org/x'
    with pytest.raises(ValueError, match='https'):
        curated_schema.validate_review_notes(data)


def test_the_shipped_curated_files_are_valid():
    curated_schema.validate_crosswalk(CROSSWALK)
    curated_schema.validate_identity_review(IDENTITY_REVIEW)
    curated_schema.validate_review_notes(REVIEW_NOTES)


def test_the_migration_sources_are_checked_too():
    """The migration file was the one curated file with no source check."""
    from pipeline import migrations
    data = copy.deepcopy(json.loads((CURATED / 'migrations.json').read_text(encoding='utf-8')))
    data['sources']['bacho-kiro']['url'] = 'http://example.org/x'
    with pytest.raises(ValueError, match='https'):
        migrations.validate(data)
