from copy import deepcopy
import pytest
from shapely.geometry import box, mapping
from pipeline.spread import build_claims
from pipeline.temporal import day_number
from pipeline.technologies import load_curated, validate


def test_regional_claims_are_sparse_finite_and_do_not_create_seed_evidence():
    data = validate(load_curated())
    cells = [{'id':'west','geometry':mapping(box(-10,0,0,10))},
             {'id':'east','geometry':mapping(box(0,0,10,10))}]
    claims, sets = build_claims(cells, {**data,'attestations':[],'coverage':[c for c in data['coverage'] if c['scope']['kind']=='world-land']}, [])
    assert len(claims) == 2
    for c in claims:
        assert c['basis'] == 'regional assumption' and 'evidence' not in c
        assert c['effective_from'] == day_number(2021)
        assert c['valid_to'] == day_number(2027)
        assert sets[c['target']] == ['east','west']
    regional = deepcopy(data['coverage'][0])
    regional['scope'] = {'kind':'geometry','geometry':mapping(box(-9,1,-1,9))}
    claims, sets = build_claims(cells, {'attestations':[],'coverage':[regional]}, [])
    assert sets[claims[0]['target']] == ['west']


@pytest.mark.parametrize('change', [
    {'through_year':2020}, {'from_year':0}, {'basis':'direct'},
    {'sources':['missing']}, {'scope':{'kind':'valley-without-geometry'}}])
def test_invalid_regional_records_are_rejected(change):
    data = load_curated()
    data['coverage'][0].update(change)
    with pytest.raises(AssertionError):
        validate(data)
