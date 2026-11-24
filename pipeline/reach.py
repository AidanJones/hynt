"""Explicit exploratory footprints, not calibrated adoption probabilities."""
from pyproj import CRS,Transformer
from shapely import transform
from shapely.geometry import Point,LineString,Polygon,box,mapping
from shapely.affinity import translate
from shapely.ops import unary_union
from pipeline.temporal import occurrence
from pipeline.validate import require

RADIUS_KM=100


def footprint(coordinates,land,radius_km=RADIUS_KM):
    """Metric buffer in an endpoint-centred azimuthal projection; not a terrain route."""
    lon=sum(p[0] for p in coordinates)/len(coordinates)
    lat=sum(p[1] for p in coordinates)/len(coordinates)
    if max(p[0] for p in coordinates)-min(p[0] for p in coordinates)>180:
        raise ValueError('Wrapped corridor requires an explicitly split source route')
    if abs(lat)>88:raise ValueError('Polar reach needs an explicit polar model')
    crs=CRS.from_proj4(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m')
    forward=Transformer.from_crs(4326,crs,always_xy=True).transform
    reverse=Transformer.from_crs(crs,4326,always_xy=True).transform
    origin=Point(coordinates[0]) if len(coordinates)==1 else LineString(coordinates)
    projected=transform(origin,forward,interleaved=False).buffer(radius_km*1000,quad_segs=12)
    raw=transform(projected,reverse,interleaved=False)
    ring=[]
    for x,y in raw.exterior.coords:
        if ring:
            while x-ring[-1][0]>180:x-=360
            while x-ring[-1][0]<-180:x+=360
        ring.append((x,y))
    unwrapped=Polygon(ring)
    pieces=[translate(unwrapped,xoff=offset).intersection(box(-180,-90,180,90)) for offset in (-360,0,360)]
    geometry=unary_union(pieces).intersection(land)
    if geometry.is_empty:return None
    from pipeline.technology_regions import polygons_only
    geometry=polygons_only(geometry).simplify(.01,preserve_topology=True)
    if geometry.is_empty:return None
    return mapping(geometry)


def build_reach(technology,land):
    records={a['id']:a for a in technology['attestations']};claims=[]
    for a in records.values():
        area=footprint([a['coordinates']],land)
        if area is None:continue
        claims.append({'id':f'local:{a["id"]}','technology':a['package'],'basis':'local reach scenario',
                       'evidence':a['id'],'effective_from':occurrence(a)['latest_exclusive']-1,
                       'valid_to':None,'sources':a['sources'],'method':'local-distance-buffer-v1',
                       'radius_km':RADIUS_KM,'display_geometry':area,
                       'assumption':'A 100 km local-contact scenario around the evidence anchor, clipped to present-day land. This distance is a model parameter, not a measured historical reach. It does not account for valleys, mountains, borders, resource needs or differences between importing an object and making it.'})
    for edge in technology['transmissions']:
        # Intellectual endpoints do not establish that a traveller/technology passed between them.
        if edge['kind']!='documented relocation':continue
        a,b=records[edge['origin']],records[edge['destination']]
        area=footprint([a['coordinates'],b['coordinates']],land)
        if area is None:continue
        claims.append({'id':f'corridor:{edge["id"]}','technology':edge['package'],'basis':'transmission corridor scenario',
                       'evidence':b['id'],'origin_evidence':a['id'],'transmission':edge['id'],
                       'effective_from':occurrence(b)['latest_exclusive']-1,'valid_to':None,
                       'sources':edge['sources'],'method':'endpoint-corridor-v1','radius_km':RADIUS_KM,
                       'display_geometry':area,
                       'assumption':'A hypothetical 100 km corridor around a connector between recorded relocation endpoints. The actual itinerary and stops are unknown. This indicates possible exposure in an exploratory scenario, not evidence of local adoption, workshops or permanent use. It appears only once the destination date is reached; no intermediate arrival dates or travel speeds are invented.'})
    return claims


def build_trade_reach(technology,land,trades):
    records={a['id']:a for a in technology['attestations']};claims=[]
    for route in trades['routes']:
        for link in route.get('technology_models',[]):
            a=records[link['seed']];require(a['package']==link['technology'],f"Trade route {route.get('id')} links a seed from another package")
            pieces=[footprint(s['coordinates'],land) for s in route['segments']]
            from shapely.geometry import shape
            area=unary_union([shape(g) for g in pieces if g])
            if area.is_empty:continue
            start=max(occurrence(a)['latest_exclusive']-1,route['time']['from_day'])
            if start>=route['time']['to_day']:continue
            claims.append({'id':f'trade:{route["id"]}:{a["id"]}','technology':a['package'],
                           'basis':'trade-network scenario','evidence':a['id'],'trade_route':route['id'],
                           'effective_from':start,'valid_to':route['time']['to_day'],'radius_km':RADIUS_KM,
                           'sources':a['sources'],'source_refs':[trades['sources'][sid] for sid in route['sources']],
                           'display_geometry':mapping(area),'method':'cited-trade-network-buffer-v1',
                           'assumption':link['note']+' The 100 km width is illustrative. A whole-route channel is shown, not a dated spread front: neither simultaneous arrival nor intermediate manufacturing is established. The network has a broad activity envelope and is clipped to present-day land.'})
    return claims
