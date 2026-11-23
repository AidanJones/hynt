"""Versioned S2 geographic index; original geometry remains authoritative."""
import hashlib
import json
from pathlib import Path
from time import perf_counter
from s2sphere import Cell, CellId, LatLng
from shapely import make_valid
from shapely.affinity import translate
from shapely.geometry import Polygon, box, mapping, shape
from shapely.ops import unary_union
from shapely.prepared import prep
from pipeline.package import deterministic_gzip
from pipeline.technology_regions import polygons_only, region_name, cell_id as legacy_id

ROOT=Path(__file__).resolve().parents[1]
GRID_VERSION='s2-v1'
LEVEL=6


def cell_key(lon,lat,level=LEVEL):
    if not -180<=lon<=180 or not -90<=lat<=90: raise ValueError('Invalid coordinates')
    return f's2:{level}:{CellId.from_lat_lng(LatLng.from_degrees(lat,lon)).parent(level).to_token()}'


def cell_polygon(id):
    """Densified geodesic edges for rendering/intersection; seam-safe longitude pieces."""
    cell=Cell(id);ring=[]
    for i in range(4):
        a,b=cell.get_vertex(i),cell.get_vertex((i+1)%4)
        for step in range(4):
            t=step/4
            p=(a*(1-t)+b*t).normalize()
            ll=LatLng.from_point(p);lon,lat=ll.lng().degrees,ll.lat().degrees
            if ring:
                while lon-ring[-1][0]>180:lon-=360
                while lon-ring[-1][0]<-180:lon+=360
            ring.append([lon,lat])
    # A pole is a shared vertex: represent its two meridians explicitly in lon/lat.
    for i,p in enumerate(list(ring)):
        if abs(p[1])>89.999999:
            before=ring[(i-1)%len(ring)][0];after=ring[(i+1)%len(ring)][0]
            while after-before>180:after-=360
            while after-before< -180:after+=360
            ring[i]=[before,p[1]]
            ring.insert(i+1,[after,p[1]])
            break
    polygon=make_valid(Polygon(ring))
    pieces=[]
    for shift in (-720,-360,0,360,720):
        shifted=translate(polygon,xoff=shift)
        if shifted.intersects(box(-180,-90,180,90)):
            part=polygons_only(shifted.intersection(box(-180,-90,180,90)))
            if not part.is_empty:pieces.append(part)
    return make_valid(unary_union(pieces))


def all_cells(level):
    for face in range(6):
        start=CellId.from_face_pos_level(face,0,0).child_begin(level)
        end=CellId.from_face_pos_level(face,0,0).child_end(level)
        while start!=end:
            yield start
            start=start.next()


def grid(land,level=LEVEL,candidate_ids=None):
    prepared=prep(land);features=[]
    for start in all_cells(level) if candidate_ids is None else candidate_ids:
        polygon=cell_polygon(start)
        if not prepared.intersects(polygon):continue
        clipped=polygons_only(make_valid(polygon.intersection(land)))
        if clipped.is_empty or clipped.area<=1e-9:continue
        point=clipped.representative_point();lon,lat=point.x,point.y
        key=f's2:{level}:{start.to_token()}'
        name=region_name(lon,lat) if lat>=-60 else 'Antarctica'
        features.append({'type':'Feature','id':key,'properties':{
            'id':key,'name':f'{name} · {lat:.1f}°, {lon:.1f}° · {start.to_token()}',
            'region':name,'anchor':[round(lon,4),round(lat,4)],
            'bounds':[round(v,6) for v in clipped.bounds],
            'parent':start.parent(2).to_token(),
            'legacy_cell':legacy_id(lon,lat)},'geometry':mapping(clipped)})
    return features


def write_grid(features,land_hash):
    folder=ROOT/'atlas/data/map-cells';folder.mkdir(exist_ok=True)
    groups={}
    for f in features:groups.setdefault(f['properties']['parent'],[]).append(f)
    partitions=[]
    for parent,rows in sorted(groups.items()):
        display=[]
        def rounded(value):
            if isinstance(value,(tuple,list)):return [rounded(v) for v in value]
            return round(value,4)
        for f in rows:
            g=mapping(shape(f['geometry']).simplify(0.01,preserve_topology=True))
            g['coordinates']=rounded(g['coordinates'])
            g=mapping(make_valid(shape(g)))
            display.append({'type':'Feature','id':f['id'],'properties':{'id':f['id']},'geometry':g})
        raw=json.dumps({'type':'FeatureCollection','features':display},separators=(',',':')).encode()
        content=deterministic_gzip(raw);filename=f'{parent}.json.gz'
        (folder/filename).write_bytes(content)
        partitions.append({'id':parent,'url':f'data/map-cells/{filename}',
                           'bounds':list(unary_union([shape(f['geometry']) for f in rows]).bounds),
                           'bytes':len(content),'sha256':hashlib.sha256(content).hexdigest()})
    metadata=[f['properties'] for f in features]
    content=deterministic_gzip(json.dumps(metadata,ensure_ascii=False,separators=(',',':')).encode())
    (folder/'index.json.gz').write_bytes(content)
    return {'version':GRID_VERSION,'system':'S2','level':LEVEL,'count':len(features),
            'land_sha256':land_hash,'index':{'url':'data/map-cells/index.json.gz','bytes':len(content),'sha256':hashlib.sha256(content).hexdigest()},
            'partitions':partitions,
            'geometry_method':'S2 geodesic edges sampled at 4 segments per edge; clipped to versioned present-day Natural Earth land. Display simplified 0.01 degrees and rounded 4 decimals; claims use unsimplified generated cells during full rebuild. Cover intersection is approximate, never a surveyed adoption boundary.'}


def main():
    from shapely.geometry import shape
    raw=(ROOT/'atlas/data/land.geojson').read_bytes();land=unary_union([shape(f['geometry']) for f in json.loads(raw)['features']])
    start=perf_counter();features=grid(land)
    manifest=write_grid(features,hashlib.sha256(raw).hexdigest())
    (ROOT/'atlas/data/map-cells.json').write_text(json.dumps(manifest,separators=(',',':')),encoding='utf-8')
    print(f'S2 level {LEVEL}: {len(features)} land cells, {sum(p["bytes"] for p in manifest["partitions"])} geometry bytes, {perf_counter()-start:.1f}s',flush=True)
    return features,manifest

if __name__=='__main__':main()
