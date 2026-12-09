"""Explicit exploratory footprints, not calibrated adoption probabilities."""
from pyproj import CRS,Transformer
from shapely import transform
from shapely.geometry import Point,LineString,Polygon,box,mapping,MultiPoint
from shapely.affinity import translate
from shapely.ops import unary_union
from pipeline.temporal import occurrence
from pipeline.validate import require
import json
from pathlib import Path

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
    from pipeline.geo import polygons_only
    geometry=polygons_only(geometry).simplify(.01,preserve_topology=True)
    if geometry.is_empty:return None
    return mapping(geometry)


def load_mechanisms():
    return json.loads((Path(__file__).parent/'curated/technology-mechanisms.json').read_text(encoding='utf-8'))


def build_reach(technology,land,rules=None):
    rules=load_mechanisms() if rules is None else rules
    records={a['id']:a for a in technology['attestations']};claims=[]
    for rule in rules['local']:
        require(rule['seed'] in records, f"Unknown reach seed {rule['seed']}")
        a=records[rule['seed']];radius=rule.get('radius_km')
        if rule.get('scope'):
            require(rule['scope']['kind']=='market-endpoint-envelope','Unknown contact scope')
            bounded=MultiPoint(rule['scope']['coordinates']).convex_hull.intersection(land)
            require(bounded.geom_type in ('Polygon','MultiPolygon') and not bounded.is_empty,'Empty market endpoint envelope')
            area=mapping(bounded)
        else:
            require(0<radius<=100 and rule['mechanism'], 'Invalid local contact rule')
            area=footprint([a['coordinates']],land,radius)
        if area is None:continue
        claims.append({'id':f'local:{a["id"]}','technology':a['package'],'basis':'local reach scenario',
                       'evidence':a['id'],'effective_from':occurrence(a)['latest_exclusive']-1,
                       'valid_to':None,'sources':a['sources'],'method':'curated-contact-buffer-v2',
                       'capabilities':a.get('capabilities',[]),'mechanism':rule['mechanism'],
                       'radius_km':radius,'scope':rule.get('scope'),'display_geometry':area,
                       'assumption':('Original schematic envelope between the cited mill supply regions, not a surveyed distribution boundary or a physical itinerary. No distance radius or transport speed is claimed. ' if rule.get('scope') else f"Selected {radius} km {rule['mechanism']} experiment. The source supports the seed activity, not this radius or uniform nearby adoption. ")+"Clipped to present-day land. Capabilities are restricted to the seed; object circulation never establishes local smelting. Retained history is not continuous use; inferred areas never become new seeds."})
    edges={e['id']:e for e in technology['transmissions']}
    for rule in rules['corridors']:
        require(rule['transmission'] in edges, 'Unknown transmission rule')
        edge=edges[rule['transmission']]
        # Intellectual endpoints do not establish that a traveller/technology passed between them.
        require(edge['kind']=='documented relocation','Intellectual endpoints cannot seed a physical corridor')
        a,b=records[edge['origin']],records[edge['destination']]
        radius=rule['radius_km'];require(0<radius<=100,'Invalid corridor width')
        area=footprint([a['coordinates'],b['coordinates']],land,radius)
        if area is None:continue
        claims.append({'id':f'corridor:{edge["id"]}','technology':edge['package'],'basis':'transmission corridor scenario',
                       'evidence':b['id'],'origin_evidence':a['id'],'transmission':edge['id'],
                       'effective_from':occurrence(b)['latest_exclusive']-1,'valid_to':None,
                       'sources':edge['sources'],'method':'curated-relocation-corridor-v2','radius_km':radius,
                       'capabilities':sorted(set(a.get('capabilities',[]))&set(b.get('capabilities',[]))),
                       'mechanism':rule['mechanism'],
                       'display_geometry':area,
                       'assumption':f'A hypothetical {radius} km corridor around a connector between recorded relocation endpoints. The actual itinerary and stops are unknown. This indicates possible exposure in an exploratory scenario, not evidence of local adoption, workshops or permanent use. It appears only once the destination date is reached; no intermediate arrival dates or travel speeds are invented.'})
    return claims


def build_trade_reach(technology,land,trades):
    records={a['id']:a for a in technology['attestations']};claims=[]
    for route in trades['routes']:
        for link in route.get('technology_models',[]):
            a=records[link['seed']];require(a['package']==link['technology'],f"Trade route {route.get('id')} links a seed from another package")
            capabilities=link.get('capabilities',[])
            require(capabilities and set(capabilities)<=set(a.get('capabilities',[])), 'Trade scenario must restrict seed capabilities')
            pieces=[footprint(s['coordinates'],land) for s in route['segments']]
            from shapely.geometry import shape
            area=unary_union([shape(g) for g in pieces if g])
            if area.is_empty:continue
            start=max(occurrence(a)['latest_exclusive']-1,route['time']['from_day'])
            if start>=route['time']['to_day']:continue
            claims.append({'id':f'trade:{route["id"]}:{a["id"]}','technology':a['package'],
                           'basis':'trade-network scenario','evidence':a['id'],'trade_route':route['id'],
                           'capabilities':capabilities,'mechanism':'exchange of paper; manufacture not inferred',
                           'effective_from':start,'valid_to':route['time']['to_day'],'radius_km':RADIUS_KM,
                           'sources':a['sources'],'source_refs':[trades['sources'][sid] for sid in route['sources']],
                           'display_geometry':mapping(area),'method':'cited-trade-network-buffer-v1',
                           'assumption':link['note']+' The 100 km width is illustrative. A whole-route channel is shown, not a dated spread front: neither simultaneous arrival nor intermediate manufacturing is established. The network has a broad activity envelope and is clipped to present-day land.'})
    return claims
