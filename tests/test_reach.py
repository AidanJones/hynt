from shapely.geometry import box,shape,Point
from pipeline.reach import build_reach,footprint
from pipeline.temporal import occurrence

def test_local_and_route_scenarios_keep_sources_wait_for_destination_and_exclude_intellectual_links():
    a={'id':'origin','package':'printing','coordinates':[3,51],'date_from':1473,'date_to':1473,'sources':['source']}
    b={**a,'id':'destination','coordinates':[0,51.5],'date_from':1476,'date_to':1476}
    edges=[{'id':'move','kind':'documented relocation','package':'printing','origin':'origin','destination':'destination','sources':['source']},
           {'id':'ideas','kind':'textual transmission','package':'printing','origin':'origin','destination':'destination','sources':['source']}]
    rules={'local':[{'seed':'origin','mechanism':'workshop contact','radius_km':10},{'seed':'destination','mechanism':'workshop contact','radius_km':25}], 'corridors':[{'transmission':'move','mechanism':'documented relocation','radius_km':20}]}
    claims=build_reach({'attestations':[a,b],'transmissions':edges},box(-10,40,10,60),rules)
    assert len(claims)==3
    corridor=next(c for c in claims if c['basis']=='transmission corridor scenario')
    assert corridor['transmission']=='move' and corridor['origin_evidence']=='origin'
    assert corridor['effective_from']==occurrence(b)['latest_exclusive']-1
    assert 'actual itinerary' in corridor['assumption'] and corridor['sources']==['source']
    assert shape(corridor['display_geometry']).is_valid
    assert shape(corridor['display_geometry']).covers(Point(1.5,51.25))
    assert sorted(c['radius_km'] for c in claims)==[10,20,25]


def test_missing_rules_produce_no_automatic_circles_and_ideas_cannot_seed_corridors():
    import pytest
    a={'id':'a','package':'algebra','coordinates':[0,51],'date_from':1000,'date_to':1100,'sources':['s']}
    data={'attestations':[a],'transmissions':[]}
    assert build_reach(data,box(-10,40,10,60),{'local':[],'corridors':[]})==[]
    data['transmissions']=[{'id':'ideas','kind':'textual transmission'}]
    with pytest.raises(ValueError,match='Intellectual endpoints'):
        build_reach(data,box(-10,40,10,60),{'local':[],'corridors':[{'transmission':'ideas'}]})

def test_local_reach_wraps_at_dateline_without_filling_the_world():
    area=shape(footprint([[179.8,10]],box(-180,-80,180,80)))
    assert area.is_valid and area.area<10
    assert area.covers(Point(179.8,10)) and not area.covers(Point(0,10))
