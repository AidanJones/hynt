import copy

import pytest

from pipeline.technologies import load_curated, validate, enrich
from pipeline.spread import build_claims
from pipeline.temporal import day_number


def test_object_observations_remain_independent_and_manufacture_is_not_inferred():
    data=validate(load_curated())
    records={a['id']:a for a in data['attestations']}
    members=[a for a in records.values() if a.get('object_id')=='diamond-sutra-868']
    assert {a['package'] for a in members}=={'printing','paper','writing'}
    assert records['paper-diamond-sutra']['capabilities']==['paper-use']
    assert all(not a['polity_eligible'] for a in members)
    assert records['iron-xinzheng-cast']['capabilities']==['iron-objects','iron-cast-objects']
    assert records['iron-merv-crucible']['capabilities']==['iron-steelmaking','iron-crucible-steel']
    assert 'iron-bloomery' in records['iron-hammeh']['capabilities']
    c=next(c for c in enrich(data)['coverage'] if c.get('seed')=='iron-merv-crucible')
    assert c['effective_from']==day_number(949,12,31)


@pytest.mark.parametrize('change',['unknown-object','same-package','mismatched-object-date','sharpened-object-date','missing-object-source','mapped-review','wrong-date-role','bad-review-source'])
def test_invalid_object_and_review_context_is_rejected(change):
    data=copy.deepcopy(load_curated())
    paper=next(a for a in data['attestations'] if a['id']=='paper-diamond-sutra')
    if change=='unknown-object':paper['object_id']='missing'
    if change=='same-package':paper.update(package='writing',capabilities=['writing-recording'])
    if change=='mismatched-object-date':paper['date_from']=867
    if change=='sharpened-object-date':paper['date']='0868-05-11'
    if change=='missing-object-source':paper['sources']=['idp-diamond-sutra']
    if change=='mapped-review':data['evidence_reviews'][0]['coordinates']=[72,34]
    if change=='wrong-date-role':data['evidence_reviews'][0]['findings'][0]['role']='ink-date'
    if change=='bad-review-source':data['evidence_reviews'][0]['findings'][0]['source']='missing'
    with pytest.raises(ValueError):validate(data)


def test_material_and_phase_ranges_do_not_become_a_copying_date_or_spread_claim():
    data=validate(load_curated());review=data['evidence_reviews'][0]
    result=next(f for f in review['findings'] if f['label'].startswith('Folio 16, 2024'))
    assert (result['from_year'],result['to_year'],result['role'])==(901,1032,'material')
    start=next(f for f in review['findings'] if f['label'].startswith('Phase start'))
    end=next(f for f in review['findings'] if f['label'].startswith('Phase end'))
    assert (start['from_year'],start['to_year'])==(799,892)
    assert (end['from_year'],end['to_year'])==(900,1102)
    assert not any('bakhshali' in a['id'] for a in data['attestations'])
    claims,_=build_claims([],{'attestations':[],'coverage':[],'evidence_reviews':[review]},[])
    assert claims==[]


def test_contextual_african_and_maya_dates_do_not_import_unreviewed_capabilities():
    records={a['id']:a for a in validate(load_curated())['attestations']}
    millet=records['farming-birimi']
    assert (millet['date_from'],millet['date_to'])==(-2100,-1400)
    assert millet['capabilities']==['farming-cultivation','farming-pearl-millet']
    calendar=records['math-san-bartolo-calendar']
    assert (calendar['date_from'],calendar['date_to'])==(-300,-200)
    assert calendar['capabilities']==['mathematics-calculation','mathematics-calendar']
    iron=records['iron-rwanda-burundi-sixth-century']
    assert (iron['date_from'],iron['date_to'])==(500,599)
    assert all(not r['polity_eligible'] for r in (millet,calendar,iron))


def test_second_shared_object_and_cast_production_have_independent_scope():
    data = enrich(validate(load_curated()))
    records = {a['id']: a for a in data['attestations']}
    members = [a for a in records.values() if a.get('object_id') == 'jikji-1377']
    assert {a['package'] for a in members} == {'printing', 'paper', 'writing'}
    assert all(a['date_from'] == a['date_to'] == 1377 for a in members)
    assert all(not a['polity_eligible'] for a in members)
    assert records['paper-jikji']['capabilities'] == ['paper-use']
    assert records['iron-coalbrookdale-coke']['capabilities'] == ['iron-smelting', 'iron-cast-production']
    assert 'iron-cast-production' not in records['iron-xinzheng-cast']['capabilities']
    coverage = next(c for c in data['coverage'] if c.get('seed') == 'iron-coalbrookdale-coke')
    assert coverage['effective_from'] == day_number(1709, 12, 31)
    assert not any(t['origin'] in {a['id'] for a in members} for t in data['transmissions'])
