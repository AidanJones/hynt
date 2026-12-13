import json
from pathlib import Path
from shapely.geometry import box, mapping, shape
from pipeline.geo import cell_id
from pipeline.technologies import load_curated

from legacy_grid import build_ledger, make_cells

ROOT=Path(__file__).resolve().parents[1]


def test_grid_is_stable_land_clipped_and_has_no_area_overlap():
    land=box(1,1,9,9)
    cells=make_cells(land)
    assert len(cells)==4
    assert cell_id(180,90)=='71:29'
    assert cell_id(-180,-60)=='0:0'
    assert sum(shape(c['geometry']).area for c in cells)==land.area
    assert all(shape(c['geometry']).within(land) for c in cells)
    for a,b in zip(cells,cells[1:],strict=False):
        assert shape(a['geometry']).intersection(shape(b['geometry'])).area==0


def test_inference_uses_latest_date_dated_borders_and_never_recurses():
    cells=make_cells(box(1,1,19,4))
    fact={'id':'fact','coordinates':[2,2],'date_from':-10,'date_to':10}
    def polity(id,west,east,start,end):
        return {'properties':{'id':id,'entity':id,'name':id,'from':start,'to':end},'geometry':mapping(box(west,1,east,4))}
    ledger=build_ledger(cells,[fact],[polity('current',1,9,-1,11),polity('future',1,19,11,100),polity('neighbour',6,19,1,100)])
    assert len(ledger['inferred'])==1
    model=ledger['inferred'][0]
    assert model['year']==10 and model['polity']['id']=='current'
    assert cell_id(7,2) in model['cells']
    assert cell_id(17,2) not in model['cells']


def test_actual_ledger_references_real_facts_cells_and_preserves_sources():
    import gzip
    data=json.loads((ROOT/'atlas/data/technology-regions.json').read_text(encoding='utf-8'))
    tech=load_curated();records={a['id']:a for a in tech['attestations']}
    read=lambda p:json.loads(gzip.decompress((ROOT/'atlas'/p['url']).read_bytes()))
    cells={c['id'] for c in read(data['grid']['index'])}
    targets=read(data['cell_sets'])
    direct=[]
    for pack in data['packages']:
        payload=read(pack)
        for claim in payload['claims']:
            if claim.get('target'):assert set(targets[claim['target']])<=cells
            if claim.get('coverage_id'):
                coverage=next(c for c in tech['coverage'] if c['id']==claim['coverage_id'])
                assert claim['sources']==coverage['sources'] and claim['technology']==coverage['package']
                assert claim['basis']==coverage['basis'] and claim['effective_from']<claim['valid_to']
                continue
            assert claim['evidence'] in records and claim['sources']
            if claim['basis']=='direct':direct.append(claim)
            elif claim['basis']=='polity assumption':
                assert claim['source_year']==records[claim['evidence']]['date_to']
                assert claim['polity']['from']<=claim['source_year']<claim['polity']['to']
                assert claim['source']=='cliopatria'
            elif claim['basis']=='connected spread scenario':
                assert claim['method']=='connected-land-access-v1'
                assert set(claim['capabilities'])<=set(records[claim['evidence']]['capabilities'])
                assert claim['arrivals'] and all(0<=i<len(cells) and type(offset) is int and offset>0 for i,offset in claim['arrivals'])
            else:
                assert shape(claim['display_geometry']).is_valid
                if claim['basis']=='catchment contact scenario':
                    assert claim['terrain_revision'] and set(claim['capabilities'])<=set(records[claim['evidence']]['capabilities'])
                else:
                    assert claim.get('scope') or 0<claim['radius_km']<=100
    assert len(direct)==len(records)
