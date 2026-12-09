from shapely.geometry import Point,shape
from pipeline.technologies import load_curated,enrich
from pipeline.temporal import day_number


def test_french_policy_dates_use_the_reviewed_historical_outline_and_subject_dates():
    records={c['id']:c for c in enrich(load_curated())['coverage']}
    writing=records['institutional-france-1882-writing']
    maths=records['institutional-france-1882-mathematics']
    assert writing['effective_from']==day_number(1882,3,28)
    assert maths['effective_from']==day_number(1882,7,27)
    area=shape(maths['scope']['geometry'])
    for xy in [(2.35,48.86),(8.74,41.92)]:assert area.covers(Point(*xy))
    for xy in [(7.75,48.58),(6.18,49.12),(3.05,36.75)]:assert not area.covers(Point(*xy))
    assert maths['capabilities']==['mathematics-calculation','mathematics-geometry']
    assert 'insufficient school premises' in maths['assumption']
    assert 'not classroom implementation' in maths['date_label']


def test_early_maori_writing_is_independent_of_the_national_policy_benchmark():
    data=enrich(load_curated());records={a['id']:a for a in data['attestations']}
    school=records['writing-rangihoua-school'];learner=records['writing-rangitawhiro-copybook']
    assert (school['date_from'],school['date_to'])==(1816,1816)
    assert (learner['date_from'],learner['date_to'])==(1820,1829)
    for r in (school,learner):
        assert r['polity_eligible'] is False and r['capabilities']==['writing-recording']
    vicinity=next(c for c in data['coverage'] if c['id']=='regional-rangihoua-writing-contact')
    assert vicinity['effective_from']==day_number(1829,12,31)
    assert not shape(vicinity['scope']['geometry']).covers(Point(174.77,-41.29))
    assert vicinity['capabilities']==['writing-recording']


def test_modern_sources_have_real_jurisdictions_and_source_precision_not_a_world_backdate():
    data=enrich(load_curated());records={c['id']:c for c in data['coverage']}
    england=records['institutional-england-mathematics']
    assert shape(england['scope']['geometry']).covers(Point(-.1,51.5))
    assert not shape(england['scope']['geometry']).covers(Point(-3.18,51.48))
    assert england['effective_from']==day_number(2016,9,30)
    assert records['institutional-south-africa-writing']['effective_from']==day_number(2012,1,31)
    assert records['institutional-india-mathematics']['effective_from']==day_number(2005,12,31)
    assert all(c['scope']['kind']=='geometry' and c['basis']=='regional evidence' for c in records.values() if c['id'].startswith('institutional-'))
    assert all(c['from_year']==2021 for c in records.values() if c['scope']['kind']=='world-land')


def test_new_zealand_uses_commencement_and_principal_islands_without_a_proficiency_claim():
    records={c['id']:c for c in enrich(load_curated())['coverage']}
    for package in ('mathematics','writing'):
        record=records['institutional-new-zealand-'+package]
        assert record['effective_from']==day_number(1878,1,1)
        area=shape(record['scope']['geometry'])
        assert area.covers(Point(174.77,-41.29))
        assert not area.covers(Point(178.45,-18.14))  # Fiji is not this jurisdiction.
        assert 'Maori attendance' in record['assumption']
        assert 'not first arrival' in record['meaning']
        assert record['capabilities']==(['mathematics-calculation'] if package=='mathematics' else ['writing-recording'])


def test_mexican_workshops_do_not_spread_manufacture_to_the_whole_polity():
    data=enrich(load_curated())
    attestations={r['id']:r for r in data['attestations']}
    coverage={r['id']:r for r in data['coverage']}
    for ident,year in [('printing-mexico-pablos',1539),('paper-culhuacan',1580)]:
        seed=attestations[ident]
        record=coverage['industrial-'+ident]
        assert not seed['polity_eligible']
        assert record['effective_from']==day_number(year,12,31)
        assert shape(record['scope']['geometry']).area < .002
        assert not shape(record['scope']['geometry']).covers(Point(-103.35,20.67))
        assert 'uninterrupted production' in record['assumption']
    assert 'exact installation date is unknown' in attestations['paper-culhuacan']['summary']
