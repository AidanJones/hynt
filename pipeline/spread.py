"""Sparse, source-linked cell claims; no per-day world snapshots."""
import hashlib
import json
from pathlib import Path
from shapely.geometry import Point, shape
from shapely.prepared import prep
from shapely.strtree import STRtree
from pipeline.map_cells import cell_key, GRID_VERSION
from pipeline.package import deterministic_gzip
from pipeline.io import iter_chunks
from pipeline.temporal import occurrence,civil_year,year_bounds
from pipeline.validate import require
from pipeline.activity import activity_window

ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'atlas/data'


def build_claims(cells,technology,polities):
    from pipeline.technologies import coverage_start, country_scopes
    records={a['id']:a for a in technology['attestations']}
    ids=[f['id'] for f in cells];known_ids=set(ids);geometries=[shape(f['geometry']) for f in cells]
    tree=STRtree(geometries);cellsets={};claims=[]
    # Parse each polity at most once, and only if some attestation year finds
    # it alive. The year filter already skipped the polities that were not
    # alive, so this removes the repeated parses rather than 469,520 of them.
    parsed={};prepared={}
    def polity_geometry(f):
        pid=f['properties']['id']
        if pid not in parsed:parsed[pid]=shape(f['geometry'])
        return parsed[pid]
    def prepared_geometry(pid,geometry):
        if pid not in prepared:prepared[pid]=prep(geometry)
        return prepared[pid]
    live={}
    def live_polities(year):
        if year not in live:
            live[year]=[f for f in polities if f['properties']['from']<=year<f['properties']['to']]
        return live[year]
    def target_set(members):
        members=sorted(set(members));key=hashlib.sha256(json.dumps(members,separators=(',',':')).encode()).hexdigest()[:20]
        require(key not in cellsets or cellsets[key]==members,'Shared cell set key collision with different membership')
        cellsets[key]=members;return key
    for a in technology['attestations']:
        time=occurrence(a);key=cell_key(*a['coordinates'])
        # A coastal/island anchor absent from the coarse land mask still retains its S2 index.
        # Such a claim can be searched; no substitute land location is invented.
        claims.append({'id':f'evidence:{a["id"]}','technology':a['package'],'basis':'direct',
                       'evidence':a['id'],'target':target_set([key] if key in known_ids else []),'grid_status':'indexed' if key in known_ids else 'outside-land-mask','occurrence':time,
                       'effective_from':time['earliest'],'valid_to':None,'sources':a['sources'],
                       'method':'evidence-history-v1','coordinates':a['coordinates'],'capabilities':a.get('capabilities',[])})
        year=civil_year(time['latest_exclusive']-1);point=Point(a['coordinates'])
        if a.get('polity_eligible') is False:continue
        for f in live_polities(year):
            p=f['properties']
            geometry=polity_geometry(f)
            if not prepared_geometry(p['id'],geometry).covers(point):continue
            members=[ids[int(i)] for i in tree.query(geometry,predicate='intersects') if geometry.intersection(geometries[int(i)]).area>1e-9]
            claims.append({'id':f'polity:{a["id"]}:{p["id"]}','technology':a['package'],
                           'basis':'polity assumption','evidence':a['id'],'target':target_set(members),
                           'effective_from':time['latest_exclusive']-1,'valid_to':None,
                           'source_year':a['date_to'],'index_year':year,
                           'sources':a['sources'],'method':'dated-polity-intersection-v2',
                           'polity':{k:p[k] for k in ['id','entity','name','from','to','source_id'] if k in p},
                           'wikipedia':p.get('wikipedia',''),'source':'cliopatria','capabilities':a.get('capabilities',[])})
    country_members={}
    countries=country_scopes() if any(c['scope']['kind']=='modern-country' for c in technology.get('coverage',[])) else {}
    for c in technology.get('coverage', []):
        if c['scope']['kind'] == 'world-land':
            members = ids
        else:
            code=c['scope'].get('code')
            if c['scope']['kind']=='modern-country' and code in country_members:
                members=country_members[code]
            else:
                area = shape(countries[code]['geometry'] if c['scope']['kind']=='modern-country' else c['scope']['geometry'])
                members = [ids[int(i)] for i in tree.query(area, predicate='intersects')
                           if area.intersection(geometries[int(i)]).area > 1e-9]
                if c['scope']['kind']=='modern-country':country_members[code]=members
        claims.append({'id':f'coverage:{c["id"]}', 'technology':c['package'],
                       'basis':c['basis'], 'coverage_id':c['id'], 'target':target_set(members),
                       'effective_from':coverage_start(c,records),
                       'valid_to':year_bounds(c['through_year'])[1],
                       'sources':c['sources'], 'method':'source-defined-regional-coverage-v1','capabilities':c.get('capabilities',[])})
    by_evidence={a['id']:a for a in technology['attestations']}
    by_coverage={c['id']:c for c in technology.get('coverage',[])}
    for claim in claims:
        record=by_coverage.get(claim.get('coverage_id')) or by_evidence.get(claim.get('evidence'))
        if record and record.get('activity') and claim['basis']!='polity assumption':
            claim['activity']=activity_window(record['activity'],technology['sources'])
    return claims,cellsets


def package_entry(package,rows,content):
    """The manifest entry for one technology package.

    A package with no claims is still published: the viewer shows it as
    having no evidence, rather than the build failing on an empty minimum.
    """
    return {'id':package['id'],'url':f'data/spread/{package["id"]}.json.gz','bytes':len(content),
            'sha256':hashlib.sha256(content).hexdigest(),'claims':len(rows),
            'from_day':min((c['effective_from'] for c in rows),default=None),'to_day':None}


def main(cells=None,grid_manifest=None):
    from pipeline.technologies import validate,load_curated,country_scopes
    from pipeline.trade_routes import main as build_trade_routes
    build_trade_routes()
    if grid_manifest is None:grid_manifest=json.loads((DATA/'map-cells.json').read_text(encoding='utf-8'))
    if cells is None:
        # Claims must never depend on simplified display tiles.
        from pipeline.map_cells import grid
        from shapely.ops import unary_union
        raw=(DATA/'land.geojson').read_bytes()
        require(hashlib.sha256(raw).hexdigest()==grid_manifest['land_sha256'],'Land geometry does not match the pinned grid SHA-256')
        cells=grid(unary_union([shape(f['geometry']) for f in json.loads(raw)['features']]))
    technology=validate(load_curated())
    manifest=json.loads((DATA/'manifest.json').read_text(encoding='utf-8'));polities={}
    years={a['date_to'] for a in technology['attestations']}
    for _chunk,chunk_features in iter_chunks(DATA,manifest,only=lambda c:any(c['from']<=y<c['to'] for y in years)):
        for f in chunk_features:polities[f['properties']['id']]=f
    claims,cellsets=build_claims(cells,technology,list(polities.values()))
    from pipeline.reach import build_reach,build_trade_reach,load_mechanisms
    from shapely.ops import unary_union
    land=unary_union([shape(f['geometry']) for f in json.loads((DATA/'land.geojson').read_bytes())['features']])
    claims.extend(build_reach(technology,land))
    from pipeline.trade_routes import load_curated as trade_data
    catalogue=trade_data();claims.extend(build_trade_reach(technology,land,catalogue))
    from pipeline.basins import build_all_basin_reach,basin_inputs
    claims.extend(build_all_basin_reach(technology,land))
    from pipeline.diffusion import build_diffusion, load_rules
    diffusion, diffusion_report=build_diffusion(cells,technology)
    claims.extend(diffusion)
    (ROOT/'pipeline/diffusion-report.json').write_text(json.dumps(diffusion_report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    code='\n'.join((ROOT/'pipeline'/name).read_text(encoding='utf-8').replace('\r\n','\n') for name in ['spread.py','reach.py','basins.py','technologies.py','temporal.py','map_cells.py','activity.py','production.py','diffusion.py'])
    revision=hashlib.sha256(json.dumps({'technology':technology,'country_scopes':country_scopes(),'basins':basin_inputs(),'mechanisms':load_mechanisms(),'diffusion':load_rules(),'trade_routes':catalogue,'grid':grid_manifest,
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
        packages.append(package_entry(package,rows,content))
    index={'schema_version':2,'grid':grid_manifest,'packages':packages,'cell_sets':target_manifest,'polity_revision':manifest['revision'],
           'diffusion':{'method':diffusion_report['method'],'profiles':diffusion_report['profiles'],'meaning':diffusion_report['meaning'],'cell_order':'lexicographic-id','geography':diffusion_report['geography']},
           'chronology':{'epoch':'0001-01-01 CE Gregorian','unit':'day','bounds':'half-open','year_view':'last Gregorian day of selected civil year'},
           'legacy':{'grid':'latlon5-v1','links':'Existing year/package links remain valid; legacy cell IDs are searchable geographic aids.'}}
    (DATA/'technology-regions.json').write_text(json.dumps(index,separators=(',',':')),encoding='utf-8')
    print(f'Packaged {len(claims)} sparse claims and {len(cellsets)} shared cell sets across {len(packages)} lazy technology files.',flush=True)
    from pipeline.technology_audit import main as build_audit
    build_audit()

if __name__=='__main__':main()
