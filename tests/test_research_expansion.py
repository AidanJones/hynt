from shapely.geometry import box,mapping
from pipeline.spread import build_claims
from pipeline.technologies import load_curated
from pipeline.map_cells import cell_key


def test_uncertain_regional_provenance_never_promotes_an_anchor_into_a_polity():
    data=load_curated()
    record=next(a for a in data['attestations'] if a['id']=='math-sulbasutras')
    cells=[{'id':cell_key(*record['coordinates']),'geometry':mapping(box(70,20,90,35))}]
    polity={'properties':{'id':'p','name':'p','entity':'p','from':-1000,'to':1},'geometry':mapping(box(70,20,90,35))}
    claims,_=build_claims(cells,{'attestations':[record]},[polity])
    assert [c['basis'] for c in claims]==['direct']
    codex=next(a for a in data['attestations'] if a['id']=='math-maya-codex')
    assert (codex['date_from'],codex['date_to'])==(1300,1521)
    assert codex['coordinates'][0]<-80 and codex['polity_eligible'] is False
    assert not any(c.get('seed')=='farming-engaruka' for c in data['coverage'])
