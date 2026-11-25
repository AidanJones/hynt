"""Shared schema checks for the curated evidence files.

Three curated files were read with no validation at all — the entity
crosswalk, the identity review and the review notes — so a typo in one of
them was applied silently. The checks that did exist for the other curated
files were written out six times, with three different rules for what a
source URL has to look like and one file that checked nothing.

These helpers give every curated file the same rules, and the files that
were read unchecked now have some.
"""
from pipeline.validate import require

#: The decisions the identity review is allowed to record.
IDENTITY_DECISIONS = ('corrected', 'retained pending specific historical evidence')


def validate_sources(sources, label='source'):
    """Every source needs a title, an author, an https URL and a locator."""
    require(isinstance(sources, dict) and sources, f'{label}: sources must be a non-empty object')
    for identifier, source in sources.items():
        require(isinstance(source, dict), f'{identifier}: source must be an object')
        require(bool(source.get('title')), f'{identifier}: source needs a title')
        require(bool(source.get('author')), f'{identifier}: source needs an author')
        require(isinstance(source.get('url'), str) and source['url'].startswith('https://'),
                f'{identifier}: source needs an https URL')
        require(bool(source.get('locator')), f'{identifier}: source needs a locator')


def validate_civil_years(record, keys, label, bounds=None, increasing=True):
    """Civil-year bounds must be non-zero integers, in range and increasing.

    ``increasing=False`` allows a single-year record, which is what a dated
    attestation of one year means.
    """
    values = []
    for key in keys:
        value = record.get(key)
        require(type(value) is int and value != 0, f'{label}: {key} must be a non-zero integer')
        values.append(value)
    if increasing:
        require(values[0] < values[-1], f'{label}: civil-year bounds must be increasing')
    if bounds is not None:
        low, high = bounds
        require(low <= values[0] and values[-1] <= high, f'{label}: civil-year range out of bounds')
    return values


def validate_crosswalk(data):
    """Check the curated identity crosswalk.

    Every entry is an explicit, cited exact-match decision. An entry without a
    reason or a citation is not reviewable, and two entries for the same
    source record are ambiguous.
    """
    require(isinstance(data, list) and data, 'The entity crosswalk must be a non-empty list')
    seen = set()
    for entry in data:
        for key in ('source_entity', 'source_name', 'entity'):
            require(bool(entry.get(key)), f'Crosswalk entry needs a {key}')
        require(bool(entry.get('reason')), 'Crosswalk entry needs a reason')
        require(bool(entry.get('source')), 'Crosswalk entry needs a source citation')
        selector = (entry['source_entity'], entry['source_name'], entry.get('source_wikipedia', ''))
        require(selector not in seen, f'Duplicate crosswalk entry for {selector[0]} {selector[1]!r}')
        seen.add(selector)
    return data


def validate_identity_review(data):
    """Check the curated identity review."""
    require(isinstance(data, dict), 'The identity review must be an object')
    require(bool(data.get('reviewed')), 'The identity review must record when it was reviewed')
    decisions = data.get('decisions')
    require(isinstance(decisions, list) and decisions, 'The identity review must record decisions')
    seen = set()
    for entry in decisions:
        for key in ('source_entity', 'source_name', 'source_article', 'proposed_entity'):
            require(bool(entry.get(key)), f'Identity review decision needs a {key}')
        require(bool(entry.get('decision')), 'Identity review decision needs a decision')
        require(entry['decision'] in IDENTITY_DECISIONS,
                f"Identity review decision {entry['decision']!r} is not one of {list(IDENTITY_DECISIONS)}")
        require(bool(entry.get('reason')), 'Identity review decision needs a reason')
        selector = (entry['source_entity'], entry['source_name'], entry['source_article'])
        require(selector not in seen, f'Duplicate identity review decision for {selector[0]} {selector[1]!r}')
        seen.add(selector)
    return data


def validate_review_notes(data):
    """Check the curated review notes.

    A note is a caveat attached to a shaped entity, so it has to name one,
    cover a real civil-year range and cite where the caveat comes from.
    """
    require(isinstance(data, list) and data, 'The review notes must be a non-empty list')
    for note in data:
        require(bool(note.get('entity')), 'Review note needs an entity')
        require(bool(note.get('text')), 'Review note needs a text')
        validate_civil_years(note, ('from', 'to'), f"Review note for {note.get('entity')}")
        sources = note.get('sources')
        require(isinstance(sources, list) and sources, 'Review note needs a source citation')
        for source in sources:
            require(bool(source.get('title')), 'Review note source needs a title')
            require(isinstance(source.get('url'), str) and source['url'].startswith('https://'),
                    'Review note source needs an https URL')
    return data
