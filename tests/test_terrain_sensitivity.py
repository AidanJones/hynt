from pipeline.terrain_sensitivity import analyse,measure
from pipeline.basins import MANIFEST


def test_real_terrain_sensitivity_is_bounded_monotone_in_budget_and_labels_artificial_experiments():
    result=analyse(paths=[MANIFEST],levels=(12,),budgets=(5,10,30),factors=(1.5,))
    assert result['sources'][0]['geometry_sha256']
    areas=[r['area_km2'] for r in result['rows']]
    assert areas==sorted(areas) and areas[0]<areas[-1]
    assert len(result['seed_uncertainty'])==4
    assert 'Synthetic' in result['barrier_experiments'][0]['meaning']
    assert measure([],{},[0,0],10)['status']=='unresolved seed'
