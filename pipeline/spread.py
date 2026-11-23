"""Sparse, source-linked cell claims; no per-day world snapshots."""
import gzip
import hashlib
import json
from pathlib import Path
from shapely.geometry import Point, shape
from shapely.strtree import STRtree
from pipeline.map_cells import cell_key, GRID_VERSION
from pipeline.package import read_collection, deterministic_gzip
from pipeline.temporal import occurrence,civil_year,year_bounds

ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'atlas/data'


def build_claims(cells,technology,polities):
    ids=[f['id'] for f in cells];geometries=[shape(f['geometry']) for f in cells]
    tree=STRtree(geometries);cellsets={};claims=[]
    def target_set(members):
        members=sorted(set(members));key=hashlib.sha256(json.dumps(members,separators=(',',':')).encode()).hexdigest()[:20]
        assert key not in cellsets or cellsets[key]==members
        cellsets[key]=members;return key
    for a in technology['attestations']:
        time=occurrence(a);key=cell_key(*a['coordinates'])
        # A coastal/island anchor absent from the coarse land mask still retains its S2 index.
        # Such a claim can be searched; no substitute land location is invented.
        claims.append({'id':f'evidence:{a["id"]}','technology':a['package'],'basis':'direct',
                       'evidence':a['id'],'target':target_set([key]),'occurrence':time,
                       'effective_from':time['earliest'],'valid_to':None,'sources':a['sources'],
                       'method':'evidence-history-v1','coordinates':a['coordinates']})
        year=civil_year(time['latest_exclusive']-1);point=Point(a['coordinates'])
        for f in polities:
            p=f['properties']
            if not p['from']<=year<p['to']:continue
            geometry=shape(f['geometry'])
            if not geometry.covers(point):continue
            members=[ids[int(i)] for i in tree.query(geometry,predicate='intersects') if geometry.intersection(geometries[int(i)]).area>1e-9]
            claims.append({'id':f'polity:{a["id"]}:{p["id"]}','technology':a['package'],
                           'basis':'polity assumption','evidence':a['id'],'target':target_set(members),
                           'effective_from':time['latest_exclusive']-1,'valid_to':None,
                           'source_year':a['date_to'],'index_year':year,
                           'sources':a['sources'],'method':'dated-polity-intersection-v2',
                           'polity':{k:p[k] for k in ['id','entity','name','from','to','source_id'] if k in p},
                           'wikipedia':p.get('wikipedia',''),'source':'cliopatria'})
    for c in technology.get('coverage', []):
        if c['scope']['kind'] == 'world-land':
            members = ids
        else:
            area = shape(c['scope']['geometry'])
            members = [ids[int(i)] for i in tree.query(area, predicate='intersects')
                       if area.intersection(geometries[int(i)]).area > 1e-9]
        claims.append({'id':f'coverage:{c["id"]}', 'technology':c['package'],
                       'basis':c['basis'], 'coverage_id':c['id'], 'target':target_set(members),
                       'effective_from':year_bounds(c['from_year'])[0],
                       'valid_to':year_bounds(c['through_year'])[1],
                       'sources':c['sources'], 'method':'source-defined-regional-coverage-v1'})
    return claims,cellsets


def main(cells=None,grid_manifest=None):
    from pipeline.technologies import validate,load_curated
    from pipeline.trade_routes import main as build_trade_routes
    build_trade_routes()
    if grid_manifest is None:grid_manifest=json.loads((DATA/'map-cells.json').read_text(encoding='utf-8'))
    if cells is None:
        # Claims must never depend on simplified display tiles.
        from pipeline.map_cells import grid
        from shapely.ops import unary_union
        raw=(DATA/'land.geojson').read_bytes()
        assert hashlib.sha256(raw).hexdigest()==grid_manifest['land_sha256']
        cells=grid(unary_union([shape(f['geometry']) for f in json.loads(raw)['features']]))
    technology=validate(load_curated())
    manifest=json.loads((DATA/'manifest.json').read_text(encoding='utf-8'));polities={}
    years={a['date_to'] for a in technology['attestations']}
    for c in manifest['chunks']:
        if any(c['from']<=y<c['to'] for y in years):
            for f in read_collection(DATA/c['url'])['features']:polities[f['properties']['id']]=f
    claims,cellsets=build_claims(cells,technology,list(polities.values()))
    from pipeline.reach import build_reach,build_trade_reach
    from shapely.ops import unary_union
    land=unary_union([shape(f['geometry']) for f in json.loads((DATA/'land.geojson').read_bytes())['features']])
    claims.extend(build_reach(technology,land))
    from pipeline.trade_routes import load_curated as trade_data
    catalogue=trade_data();claims.extend(build_trade_reach(technology,land,catalogue))
    code='\n'.join((ROOT/'pipeline'/name).read_text(encoding='utf-8').replace('\r\n','\n') for name in ['spread.py','reach.py'])
    revision=hashlib.sha256(json.dumps({'technology':technology,'trade_routes':catalogue,'grid':grid_manifest,
        'polities':manifest['revision'],'model_code_sha256':hashlib.sha256(code.encode()).hexdigest()},sort_keys=True,separators=(',',':')).encode()).hexdigest()
    for claim in claims:claim.update(recorded_revision=revision,supersedes=None)
    folder=DATA/'spread';folder.mkdir(exist_ok=True);packages=[]
    targets=deterministic_gzip(json.dumps(cellsets,separators=(',',':')).encode())
    (folder/'cell-sets.json.gz').write_bytes(targets)
    target_manifest={'url':'data/spread/cell-sets.json.gz','bytes':len(targets),'sha256':hashlib.sha256(targets).hexdigest(),'count':len(cellsets)}
    for package in technology['packages']:
        rows=sorted([c for c in claims if c['technology']==package['id']],key=lambda c:(c['effective_from'],c['id']))
        result={'schema_version':2,'grid_version':GRID_VERSION,'claims':rows,
                'source_revision':manifest['revision'],'method':'Evidence history and explicit polity hypotheses; no recursive spread, no later-conquest propagation; null valid_to means retained history, not continuous adoption.'}
        raw=json.dumps(result,ensure_ascii=False,separators=(',',':')).encode();content=deterministic_gzip(raw)
        filename=package['id']+'.json.gz';(folder/filename).write_bytes(content)
        packages.append({'id':package['id'],'url':f'data/spread/{filename}','bytes':len(content),
                         'sha256':hashlib.sha256(content).hexdigest(),'claims':len(rows),
                         'from_day':min(c['effective_from'] for c in rows),'to_day':None})
    index={'schema_version':2,'grid':grid_manifest,'packages':packages,'cell_sets':target_manifest,'polity_revision':manifest['revision'],
           'chronology':{'epoch':'0001-01-01 CE Gregorian','unit':'day','bounds':'half-open','year_view':'last Gregorian day of selected civil year'},
           'legacy':{'grid':'latlon5-v1','links':'Existing year/package links remain valid; legacy cell IDs are searchable geographic aids.'}}
    (DATA/'technology-regions.json').write_text(json.dumps(index,separators=(',',':')),encoding='utf-8')
    print(f'Packaged {len(claims)} sparse claims and {len(cellsets)} shared cell sets across {len(packages)} lazy technology files.',flush=True)

if __name__=='__main__':main()
