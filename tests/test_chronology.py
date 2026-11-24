"""Civil-year conventions must be explicit.

The pipeline previously carried three near-identical year helpers with
confusing names: an astronomical-to-civil converter, a civil-year ordinal
defined inline as a lambda, and two separate copies of "the next civil year".
Two of them disagreed by one year for BCE spans, so they had to be renamed and
given one shared implementation.
"""
import pytest

from pipeline.chronology import (
    BP_EPOCH,
    astronomical_to_civil,
    bp_to_civil,
    civil_ordinal,
    next_civil_year,
)


def test_astronomical_to_civil_has_no_year_zero():
    assert astronomical_to_civil(1) == 1
    assert astronomical_to_civil(0) == -1
    assert astronomical_to_civil(-1) == -2


def test_civil_ordinal_counts_backwards_from_one_ce():
    assert civil_ordinal(1) == 0
    assert civil_ordinal(2) == 1
    assert civil_ordinal(-1) == -1
    assert civil_ordinal(-100) == -100


def test_civil_ordinal_is_strictly_increasing_across_the_year_zero_gap():
    assert civil_ordinal(-1) < civil_ordinal(1)
    assert civil_ordinal(-2) < civil_ordinal(-1) < civil_ordinal(1) < civil_ordinal(2)


def test_the_two_ordinal_conventions_are_not_interchangeable():
    """They differ by one for every year, which is exactly the trap."""
    for year in (-100, -45, -2, -1, 1, 2, 117, 1920):
        assert civil_ordinal(year) != astronomical_to_civil(year)
    assert astronomical_to_civil(-100) == -101
    assert civil_ordinal(-100) == -100


def test_the_ambiguous_civil_helper_name_is_gone():
    """`chronology.civil` read as a peer of `civil_ordinal` but meant something else."""
    import pipeline.chronology as chronology

    assert not hasattr(chronology, 'civil'), (
        'chronology.civil is ambiguous with civil_ordinal; use astronomical_to_civil'
    )


def test_bp_to_civil_uses_the_1950_epoch():
    assert BP_EPOCH == 1950
    assert bp_to_civil(0) == 1950
    assert bp_to_civil(1950) == -1
    assert bp_to_civil(1951) == -2


@pytest.mark.parametrize(('year', 'expected'), [(-2, -1), (-1, 1), (1, 2), (2024, 2025)])
def test_next_civil_year_skips_the_year_zero(year, expected):
    assert next_civil_year(year) == expected


def test_build_and_temporal_share_one_next_civil_year():
    """build.next_year and temporal.year_bounds must not drift apart."""
    from pipeline.build import next_year
    from pipeline.temporal import day_number, year_bounds

    for year in (-100, -2, -1, 1, 2, 117, 1920, 2026):
        assert next_year(year) == next_civil_year(year)
        assert year_bounds(year)[1] == day_number(next_civil_year(year))


def test_review_entities_uses_the_shared_civil_ordinal():
    """The inline private lambda must agree with the shared helper."""
    from pipeline import review_entities

    polygon = lambda offset: {
        'type': 'Polygon',
        'coordinates': [[[offset, offset], [offset + 1, offset], [offset + 1, offset + 1], [offset, offset]]],
    }
    features = {
        'x': {'geometry': polygon(0), 'properties': {'id': 'x'}},
        'y': {'geometry': polygon(5), 'properties': {'id': 'y'}},
    }
    pairs = [{'a': 'x', 'b': 'y', 'from': -100, 'to': 50}]
    rows = review_entities.temporal_review(pairs, features)
    assert rows[0]['civil_years'] == civil_ordinal(50) - civil_ordinal(-100) == 149
