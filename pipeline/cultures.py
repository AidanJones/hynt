"""Package selected GPL-licensed culture reconstructions with corresponding source."""
import hashlib,json
from pathlib import Path
from shapely import make_valid
from shapely.geometry import shape,mapping
from pipeline.validate import require
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'atlas/data'

def build(curated,bundle):
    require(curated['revision']==bundle['revision'] and curated['licence']=='GPL-3.0-only',
            'Curated selection and source bundle disagree on revision or licence')
    source={(r['snapshot'],r['source_index']):r for r in bundle['records']}
    features=[];ids=set()
    for r in curated['selection']:
        require(r['id'] not in ids,f"Duplicate culture ID {r['id']}")
        ids.add(r['id'])
        require(curated['coverage_from']<=r['snapshot']<r['to']<=curated['coverage_to'],
                f"{r['id']}: snapshot window falls outside the import coverage")
        require(r['snapshot']!=0 and r['to']!=0,f"{r['id']}: civil-year bounds must be non-zero")
        original=source[(r['snapshot'],r['source_index'])]['feature']
        require(original['properties']['NAME']==r['source_name'],
                f"{r['id']}: source name does not match the bundled record")
        require(r['references'] and all(s in curated['references'] for s in r['references']),
                f"{r['id']}: missing or unknown reference")
        geometry=make_valid(shape(original['geometry'])).simplify(0.01,preserve_topology=True)
        require(geometry.is_valid and not geometry.is_empty and geometry.geom_type in ('Polygon','MultiPolygon'),
                f"{r['id']}: geometry must be a valid, non-empty polygon")
        properties={'id':r['id'],'entity':r['entity'],'name':r['name'],'layer':'culture','kind':'archaeological-culture',
            'from':r['snapshot'],'to':r['to'],'snapshot_year':r['snapshot'],'confidence':'unknown',
            'colour':r['colour'],'summary':r['summary'],'references':r['references'],
            'source_index':r['source_index'],'source_properties':original['properties'],
            'geometry_status':'partial interpretive reconstruction','licence':'GPL-3.0-only'}
        features.append({'type':'Feature','id':r['id'],'properties':properties,'geometry':mapping(geometry)})
    return {'type':'FeatureCollection','features':features,'references':curated['references'],'revision':curated['revision'],
        'coverage_from':curated['coverage_from'],'coverage_to':curated['coverage_to'],'licence':'GPL-3.0-only',
        'method':'Snapshot outlines carried until the next selected source snapshot or import coverage boundary; not culture start/end dates. Partial reconstructions, not ethnic, genetic or political borders.'}

def main():
    curated=json.loads((ROOT/'pipeline/curated/cultures.json').read_text(encoding='utf-8'))
    bundle=json.loads((ROOT/'pipeline/curated/culture-sources.json').read_text(encoding='utf-8'))
    result=build(curated,bundle)
    licence=(OUT/'cultures/LICENSE.txt').read_bytes()
    require(hashlib.sha256(licence).hexdigest()==bundle['licence_sha256'],
            'Bundled culture licence bytes do not match the pinned SHA-256')
    (OUT/'cultures.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    (OUT/'cultures/source.json').write_text(json.dumps(bundle,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(f'Packaged {len(result["features"])} selected culture snapshots, corresponding source and GPL licence.')
if __name__=='__main__':main()
