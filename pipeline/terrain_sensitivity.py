"""Reproducible parameter sensitivity, never empirical historical calibration."""
from shapely import transform
from shapely.geometry import Point
from pyproj import Transformer
from pipeline.basins import CURATED,MANIFEST,ROOT,GEOD,load_basins,fragments,graph,bounded_costs,encode
from pipeline.technologies import load_curated


def measure(nodes,edges,point,budget):
    seeds=[n for n in nodes if n['geometry'].covers(Point(point))]
    if len(seeds)!=1:return {'status':'unresolved seed','fragments':0,'area_km2':None,'basins':[]}
    costs=bounded_costs(edges,seeds[0]['id'],budget)
    selected=[n for n in nodes if n['id'] in costs]
    return {'status':'scenario','fragments':len(selected),'area_km2':round(sum(n['area_km2'] for n in selected),3),
            'basins':sorted({n['basin']['huc12'] for n in selected})}


def analyse(paths=None,levels=(11,12,13),budgets=(5,10,15,30),factors=(1,1.5,2)):
    technology=load_curated();rows=[];uncertainty=[];barriers=[];sources=[]
    for path in paths or [MANIFEST,CURATED/'wales-basins.json']:
        m,features=load_basins(path);seed=next(a for a in technology['attestations'] if a['id']==m['seed'])
        sources.append({'seed':seed['id'],'geometry_sha256':m['geometry_sha256'],'river_sha256':m.get('river_sha256')})
        project=Transformer.from_crs(4326,m.get('area_crs',5070),always_xy=True).transform
        for level in levels:
            nodes=fragments(features,level,project)
            for n in nodes:n['area_km2']=transform(n['geometry'],project,interleaved=False).area/1e6
            for factor in factors:
                edges=graph(nodes,factor)
                for budget in budgets:
                    rows.append({'seed':seed['id'],'level':level,'upstream_factor':factor,'budget_km':budget,
                                 **measure(nodes,edges,seed['coordinates'],budget)})
                if level==12 and factor==1.5:
                    for bearing in (0,90,180,270):
                        lon,lat,_=GEOD.fwd(*seed['coordinates'],bearing,500)
                        uncertainty.append({'seed':seed['id'],'offset_metres':500,'bearing':bearing,
                                            **measure(nodes,edges,[lon,lat],m['cost_budget_km'])})
                    seed_basin=next((n['basin'] for n in nodes if n['geometry'].covers(Point(seed['coordinates']))),None)
                    downstream=seed_basin['tohuc'] if seed_basin else None
                    if downstream:
                        blocked=graph(nodes,factor,[downstream])
                        barriers.append({'seed':seed['id'],'blocked_basin':downstream,
                                         'meaning':'Synthetic removal of a source link, not a documented historical barrier',
                                         **measure(nodes,blocked,seed['coordinates'],m['cost_budget_km'])})
    return {'schema_version':1,'sources':sources,'rows':rows,'seed_uncertainty':uncertainty,'barrier_experiments':barriers,
            'meaning':'Parameter sensitivity of hypothetical current-terrain contact. Budgets and upstream factors are not calibrated speeds or probabilities. Seed offsets are tests, not new findspots. Historical river changes and source conflicts remain external research uncertainties.'}


def main():
    result=analyse();folder=ROOT/'benchmarks';folder.mkdir(exist_ok=True)
    (folder/'terrain-sensitivity.json').write_bytes(encode(result))
    lines=['# Terrain contact sensitivity — 8 December 2026','',result['meaning'],'',
           '| Seed | Level | Area range across parameter choices (km²) |','| --- | ---: | ---: |']
    for seed in sorted({r['seed'] for r in result['rows']}):
        for level in (11,12,13):
            areas=[r['area_km2'] for r in result['rows'] if r['seed']==seed and r['level']==level and r['area_km2'] is not None]
            lines.append(f'| {seed} | {level} | {min(areas):.3f}–{max(areas):.3f} |')
    lines+=['','The ranges mix budgets 5/10/15/30 weighted km and upstream factors 1/1.5/2. They are sensitivity ranges, not confidence intervals. Coarse cells can include their whole seed fragment even at a small budget; finer resolution does not by itself validate a model.',
            '',f"Seed-offset tests: {len(result['seed_uncertainty'])}; synthetic barrier experiments: {len(result['barrier_experiments'])}. Full rows and current geometry hashes: `benchmarks/terrain-sensitivity.json` and the curated pilot manifests."]
    (ROOT/'TERRAIN_SENSITIVITY.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(f"Measured {len(result['rows'])} parameter configurations, {len(result['seed_uncertainty'])} seed offsets and {len(result['barrier_experiments'])} synthetic link removals.")


if __name__=='__main__':main()
