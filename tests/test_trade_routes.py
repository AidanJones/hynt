import json
from pathlib import Path
from shapely.geometry import box
from pipeline.trade_routes import load_curated
from pipeline.reach import build_trade_reach

ROOT=Path(__file__).resolve().parents[1]
def test_cited_trade_catalogue_is_reproducible_and_global():
    data=load_curated()
    assert json.loads((ROOT/'atlas/data/trade-routes.json').read_text(encoding='utf-8'))==data
    assert len(data['routes'])==14
    assert {'land','sea','canal'}=={r['kind'] for r in data['routes']}
    assert any(r['id']=='qhapaq-nan' for r in data['routes']) and any(r['id']=='santa-fe' for r in data['routes'])

def test_trade_reach_is_an_explicit_seed_specific_hypothesis_not_every_technology():
    tech=json.loads((ROOT/'atlas/data/technologies.json').read_text(encoding='utf-8'))
    claims=build_trade_reach(tech,box(-180,-80,180,80),load_curated())
    assert len(claims)==1 and claims[0]['technology']=='paper'
    assert claims[0]['trade_route']=='silk-tianshan' and claims[0]['source_refs']
    assert claims[0]['valid_to']>claims[0]['effective_from']
    assert 'not a dated spread front' in claims[0]['assumption']
