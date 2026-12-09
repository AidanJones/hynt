import json
from shapely.geometry import box,shape,Point
from pipeline.basins import CURATED,load_basins,build_basin_reach
from pipeline.technologies import load_curated
from pipeline.temporal import occurrence


def test_reviewed_welsh_seed_and_joined_river_links_do_not_jump_the_rhondda_divide(tmp_path):
    manifest,features=load_basins(CURATED/'wales-basins.json')
    assert len(features)==7 and manifest['river_sha256']
    seed=next(a for a in load_curated()['attestations'] if a['id']=='iron-llyn-fawr')
    matches=[f for f in features if shape(f['geometry']).covers(Point(seed['coordinates']))]
    assert len(matches)==1 and matches[0]['properties']['huc12']=='GB110058032430'
    c=build_basin_reach(load_curated(),box(-180,-90,180,90),CURATED/'wales-basins.json',tmp_path/'report.json')[0]
    assert c['capabilities']==['iron-objects'] and c['effective_from']==occurrence(seed)['latest_exclusive']-1
    assert not set(c['basins'])&{'GB109057027200','GB109057027210'}
    assert c['network_geometry'] and 'Ordnance Survey' in c['attribution']
    assert shape(c['display_geometry']).is_valid
    assert json.loads((tmp_path/'report.json').read_text())['reachable_fragments']>1
