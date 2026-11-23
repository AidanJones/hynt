import json
from datetime import date
from pathlib import Path
import pytest
from shapely.geometry import Point,box,shape
from s2sphere import CellId
from pipeline.temporal import day_number,occurrence
from pipeline.map_cells import cell_key,cell_polygon
from pipeline.spread import build_claims
from shapely.geometry import mapping

def test_distributed_grid_and_claim_shards_match_versioned_hashes():
    import gzip,hashlib
    root=Path(__file__).resolve().parents[1]/'atlas'
    index=json.loads((root/'data/technology-regions.json').read_text(encoding='utf-8'))
    assert index['schema_version']==2 and index['grid']['system']=='S2'
    all_parts=[index['grid']['index'],index['cell_sets'],*index['grid']['partitions'],*index['packages']]
    ids=set()
    for part in all_parts:
        raw=(root/part['url']).read_bytes()
        assert len(raw)==part['bytes'] and hashlib.sha256(raw).hexdigest()==part['sha256']
        payload=json.loads(gzip.decompress(raw))
        if 'features' in payload:
            for f in payload['features']:
                assert f['id'] not in ids;ids.add(f['id'])
                geometry=shape(f['geometry'])
                assert geometry.is_valid and not geometry.is_empty
    assert len(ids)==index['grid']['count']

def test_day_arithmetic_original_precision_and_calendar_conversion():
    for y in [1,4,100,400,1066,2026]:assert day_number(y)==(date(y,1,1)-date(1,1,1)).days
    assert day_number(-1,12,31)+1==day_number(1)
    assert day_number(1066,10,14,'julian')==day_number(1066,10,20)
    with pytest.raises(ValueError):day_number(0)
    with pytest.raises(ValueError):day_number(1900,2,29)
    assert occurrence({'year':105})['latest_exclusive']-occurrence({'year':105})['earliest']==365
    assert occurrence({'year':1066,'date':'1066-10-14','calendar':'julian'})['precision']=='day'
    assert occurrence({'date_parts':{'year':-1,'month':12}})['latest_exclusive']==0

def test_sparse_polity_claims_wait_for_uncertainty_and_do_not_recurse():
    cells=[{'id':cell_key(2,2),'geometry':mapping(box(1,1,9,4))},{'id':cell_key(17,2),'geometry':mapping(box(11,1,19,4))}]
    fact={'id':'a','package':'writing','coordinates':[2,2],'date_from':-10,'date_to':10,'sources':['source']}
    def p(id,w,e,start,end):return {'properties':{'id':id,'entity':id,'name':id,'from':start,'to':end},'geometry':mapping(box(w,1,e,4))}
    claims,sets=build_claims(cells,{'attestations':[fact]},[p('current',1,9,-1,11),p('future',1,19,11,100),p('neighbour',6,19,1,100)])
    models=[c for c in claims if c['basis']=='polity assumption']
    assert len(models)==1 and models[0]['polity']['id']=='current'
    assert models[0]['effective_from']==day_number(11)-1
    assert sets[models[0]['target']]==[cell_key(2,2)]
    fact.update(date_from=1066,date_to=1066,date='1066-12-31',calendar='julian')
    claims,_=build_claims(cells,{'attestations':[fact]},[p('new-year',1,9,1067,1068)])
    model=next(c for c in claims if c['basis']=='polity assumption')
    assert model['source_year']==1066 and model['index_year']==1067

@pytest.mark.parametrize('lon,lat',[(179.99,10),(-179.99,-10),(0,89.99),(0,-89.99),(-3,52),(31,30)])
def test_s2_identity_and_rendering_cover_seams_poles_and_points(lon,lat):
    key=cell_key(lon,lat);id=CellId.from_token(key.split(':')[-1]);geometry=cell_polygon(id)
    assert geometry.is_valid and geometry.covers(Point(lon,lat))
    assert id.parent(5).contains(id)
    assert all(-180<=x<=180 and -90<=y<=90 for x,y in [geometry.bounds[:2],geometry.bounds[2:]])
