from shapely.geometry import box,shape,Point
from pipeline.reach import build_reach,footprint
from pipeline.temporal import occurrence

def test_local_and_route_scenarios_keep_sources_wait_for_destination_and_exclude_intellectual_links():
    a={'id':'origin','package':'printing','coordinates':[3,51],'date_from':1473,'date_to':1473,'sources':['source']}
    b={**a,'id':'destination','coordinates':[0,51.5],'date_from':1476,'date_to':1476}
    edges=[{'id':'move','kind':'documented relocation','package':'printing','origin':'origin','destination':'destination','sources':['source']},
           {'id':'ideas','kind':'textual transmission','package':'printing','origin':'origin','destination':'destination','sources':['source']}]
    claims=build_reach({'attestations':[a,b],'transmissions':edges},box(-10,40,10,60))
    assert len(claims)==3
    corridor=next(c for c in claims if c['basis']=='transmission corridor scenario')
    assert corridor['transmission']=='move' and corridor['origin_evidence']=='origin'
    assert corridor['effective_from']==occurrence(b)['latest_exclusive']-1
    assert 'actual itinerary' in corridor['assumption'] and corridor['sources']==['source']
    assert shape(corridor['display_geometry']).is_valid
    assert shape(corridor['display_geometry']).covers(Point(1.5,51.25))
    assert all(c['radius_km']==100 for c in claims)

def test_local_reach_wraps_at_dateline_without_filling_the_world():
    area=shape(footprint([[179.8,10]],box(-180,-80,180,80)))
    assert area.is_valid and area.area<10
    assert area.covers(Point(179.8,10)) and not area.covers(Point(0,10))
