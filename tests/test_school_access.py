"""Local observations must not turn policy, opening dates or reports into prevalence."""
import pytest
from shapely.geometry import Point, shape

from pipeline.temporal import day_number
from pipeline.technologies import enrich, load_curated, validate


@pytest.mark.parametrize('stem,year,month,day,kind', [
    ('otaki-teaching-1858', 1858, 1, 8, 'teacher testimony'),
    ('otaki-assessment-1867', 1867, 6, 3, 'contemporary inspection account'),
    ('maketu-teaching-1867', 1867, 1, 28, 'teacher report')])
def test_local_learning_keeps_its_account_date_and_independent_subjects(stem, year, month, day, kind):
    records = {a['id']: a for a in enrich(validate(load_curated()))['attestations']}
    for package, capability in [('writing', 'writing-recording'), ('mathematics', 'mathematics-calculation')]:
        record = records[package+'-'+stem]
        assert record['temporal']['earliest'] == day_number(year, month, day)
        assert record['temporal']['latest_exclusive'] == day_number(year, month, day)+1
        assert record['capabilities'] == [capability]
        assert not record['polity_eligible']
        assert kind in record['evidence']
    # The 1867 Maketu subject account is not backdated to the 1866 school opening.
    if 'maketu' in stem:
        assert records['mathematics-'+stem]['temporal']['earliest'] > day_number(1866, 11, 21)


def test_named_maori_writer_is_year_level_and_does_not_establish_arithmetic():
    data = enrich(validate(load_curated()))
    record = next(a for a in data['attestations'] if a['id'] == 'writing-tamihana-letters-1835')
    assert (record['date_from'], record['date_to']) == (1835, 1835)
    assert record['temporal']['precision'] == 'year'
    assert record['capabilities'] == ['writing-recording']
    assert 'regional index' in record['place']
    assert not any(c.get('seed') == record['id'] for c in data['coverage'])


def test_school_vicinity_hypotheses_wait_for_evidence_and_are_not_jurisdictions():
    data = enrich(validate(load_curated()))
    regions = {r['id']: r for r in data['coverage']}
    for site, date in [('otaki', (1858, 1, 8)), ('maketu', (1867, 1, 28))]:
        for package in ('mathematics', 'writing'):
            record = regions['regional-'+site+'-'+package+'-access']
            assert record['basis'] == 'regional assumption'
            assert record['effective_from'] == day_number(*date)
            area = shape(record['scope']['geometry'])
            assert area.area < .01
            assert not area.covers(Point(174.77, -41.29))  # Wellington is not the selected school vicinity.
            assert not area.covers(Point(173.44, -35.11))  # Not the Northland locality with a similar name.
            assert 'not an attendance catchment' in record['assumption']
            assert len(record['capabilities']) == 1


def test_observed_learning_does_not_move_the_national_policy_or_french_law():
    regions = {r['id']: r for r in enrich(validate(load_curated()))['coverage']}
    assert regions['institutional-new-zealand-mathematics']['effective_from'] == day_number(1878, 1, 1)
    assert regions['institutional-new-zealand-writing']['effective_from'] == day_number(1878, 1, 1)
    assert regions['institutional-france-1882-writing']['effective_from'] == day_number(1882, 3, 28)
