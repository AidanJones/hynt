from copy import deepcopy

import pytest
from shapely.geometry import MultiPolygon, box, mapping

from pipeline.diffusion import (arrival_offset, build_diffusion, connected_area,
                                distance, load_rules, permitted, shortest_paths)
from pipeline.map_cells import cell_key
from pipeline.temporal import day_number, occurrence


def fixture():
    cells = [{'id':cell_key(x,10), 'geometry':mapping(box(x-.3,9.7,x+.3,10.3)),
              'properties':{'anchor':[x,10]}} for x in [0,2,4]]
    ids=[c['id'] for c in cells]
    graph={ids[0]:[(ids[1],100)],ids[1]:[(ids[0],100),(ids[2],100)],ids[2]:[(ids[1],100)]}
    record={'id':'fact','package':'paper','coordinates':[0,10], 'date_from':1900,'date_to':1910,
            'capabilities':['paper-use'],'sources':['source']}
    tech={'attestations':[record], 'capability_definitions':{'paper':[{'id':'paper-use'},{'id':'paper-making'}]}}
    return cells,graph,tech


def test_front_waits_for_latest_evidence_and_adds_elapsed_time_without_promoting_capabilities():
    cells,graph,tech=fixture()
    claims,report=build_diffusion(cells,tech,graph)
    assert len(claims)==1 and report['arrival_entries']==2
    claim=claims[0]
    assert claim['effective_from']==occurrence(tech['attestations'][0])['latest_exclusive']-1
    assert claim['capabilities']==['paper-use'] and claim['evidence']=='fact'
    offsets=sorted(offset for _,offset in claim['arrivals'])
    assert offsets[0]==pytest.approx(10*365.2425,abs=1)
    assert offsets[1]>offsets[0]
    assert claim['effective_from']+offsets[0]>day_number(1920)
    assert report['by_package']=={'paper':1}


def test_paths_respect_connectivity_allowed_domains_and_total_distance_budget():
    graph={'a':[('b',10),('island',5)],'b':[('a',10),('c',10)],'c':[('b',10)],'island':[]}
    assert shortest_paths(graph,'a',15,lambda key:key!='island')=={'a':0,'b':10}
    assert shortest_paths({'a':[],'b':[]},'a',100,lambda _:True)=={'a':0}


def test_multifragment_cell_cannot_connect_islands_through_one_coarse_node():
    cell={'geometry':mapping(MultiPolygon([box(0,0,1,1),box(2,0,3,1)])), 'properties':{'anchor':[.5,.5]}}
    assert connected_area(cell).equals(box(0,0,1,1))


def test_crop_guards_prevent_ancient_andes_from_seeding_north_america_or_amazon():
    rules=load_rules()
    assert permitted('farming-potatoes',[-69,-16],[-72,-12],rules)
    assert not permitted('farming-potatoes',[-69,-16],[-75,40],rules)
    assert not permitted('farming-potatoes',[-69,-16],[-50,-5],rules)
    assert not permitted('farming-african-rice',[-4,15],[110,30],rules)
    assert not permitted('writing-recording',[30,30],[30,80],rules)


def test_invalid_rates_fail_and_original_evidence_is_not_mutated():
    cells,graph,tech=fixture()
    original=deepcopy(tech)
    build_diffusion(cells,tech,graph)
    assert tech==original
    rules=load_rules();rules['profiles']['exchange']['km_per_year']=0
    with pytest.raises(AssertionError,match='parameters'):
        build_diffusion(cells,tech,graph,rules)


def test_continuous_day_clock_handles_bce_ce_seam_and_later_rate_transition():
    assert distance([179,0],[-179,0])==pytest.approx(222.39,rel=.001)
    profile={'km_per_year':1,'max_km':1000}
    assert arrival_offset(2,day_number(-1),profile)==731
    profile['after_1500_km_per_year']=5
    assert arrival_offset(100,day_number(1600),profile)==7305
    assert arrival_offset(100,day_number(1400),profile)>arrival_offset(100,day_number(1600),profile)
