"""Reproduce pinned historical policy outlines from published polity geometry.

Run after changing a reviewed historical selection, then rebuild technologies
and spread. This indexes a document's jurisdiction; it does not survey schools.
"""
import hashlib
import json

from shapely.geometry import box, mapping, shape

from pipeline.io import DATA, ROOT, iter_chunks, load_manifest, write_json
from pipeline.validate import require

CURATED=ROOT/'pipeline/curated'
FRANCE={'id':'france-1882-metropolitan','polity_id':'polity:cliopatria:11932',
        'year':1882,'clip_bbox':[-6,41.2,10,51.5]}


def historical_region(selection, data=DATA):
    manifest=load_manifest(data)
    year=selection['year']
    matches={}
    for _,features in iter_chunks(data,manifest,only=lambda c:c['from']<=year<c['to']):
        for feature in features:
            p=feature['properties']
            if p['id']==selection['polity_id'] and p['from']<=year<p['to']:
                matches[p['id']]=feature
    require(len(matches)==1,'Historical policy selection must name one active polity shape')
    feature=next(iter(matches.values()))
    geometry=shape(feature['geometry']).intersection(box(*selection['clip_bbox']))
    require(not geometry.is_empty and geometry.is_valid and geometry.geom_type in ('Polygon','MultiPolygon'),
            'Historical policy selection must produce a non-empty polygon')
    sources=json.loads((data/'sources.json').read_text(encoding='utf-8'))
    source=sources['cliopatria']
    return {**selection,'source_revision':manifest['revision'],
            'source_url':source['url'],'licence':source['licence'],
            'source_feature_sha256':hashlib.sha256(json.dumps(feature,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
            'source_geometry_changes':source['changes'],
            'source_properties':feature['properties'],
            'meaning':'Dated, generalised metropolitan jurisdiction index; not a school survey or a claim of uniform implementation.',
            'geometry':mapping(geometry)}


def main():
    region=historical_region(FRANCE)
    write_json(CURATED/'historical-institutional-regions.json',{'regions':[region]},indent=2)
    path=CURATED/'technology-coverage.json'
    coverage=json.loads(path.read_text(encoding='utf-8'))
    for record in coverage['coverage']:
        if record['scope'].get('region_ref')==region['id']:
            record['scope']['geometry']=region['geometry']
    write_json(path,coverage,indent=2)
    print('Refreshed France 1882 policy index and linked coverage geometries.')


if __name__=='__main__':
    main()
