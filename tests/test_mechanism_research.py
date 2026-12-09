from shapely.geometry import box
from pipeline.technologies import load_curated
from pipeline.reach import load_mechanisms,build_reach


def test_research_rates_remain_case_comparisons_and_regional_anchors_do_not_receive_local_circles():
    data=load_curated();case=data['spread_reference_cases'][0]
    assert case['use']=='comparison-only' and case['technology']=='farming'
    assert all(r['min_km_per_year']<r['max_km_per_year'] for r in case['comparisons'])
    rules=load_mechanisms()
    assert not {'farming-middle-east','farming-britain'}&{r['seed'] for r in rules['local']}
    claims=build_reach(data,box(-180,-80,180,80),rules)
    mill=next(c for c in claims if c['evidence']=='paper-rittenhouse')
    assert mill['radius_km'] is None and mill['scope']['kind']=='market-endpoint-envelope'
    assert not any(c.get('transmission')=='paper-korea-japan' for c in claims)
