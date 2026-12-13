"""Sparse, bounded land-connected access scenarios rooted only in dated evidence."""
import heapq
import json
import math
from collections import Counter
from pathlib import Path

from s2sphere import CellId
from shapely.affinity import translate
from shapely.geometry import Point, Polygon, box, shape

from pipeline.map_cells import cell_key
from pipeline.temporal import day_number, occurrence, year_bounds
from pipeline.validate import require

ROOT = Path(__file__).resolve().parents[1]
DAYS_PER_YEAR = 365.2425


def load_rules():
    return json.loads((ROOT/'pipeline/curated/diffusion-rules.json').read_text(encoding='utf-8'))


def distance(a, b):
    """Great-circle distance for graph edge costs, in kilometres."""
    lat1, lat2 = math.radians(a[1]), math.radians(b[1])
    dlat, dlon = lat2-lat1, math.radians(b[0]-a[0])
    value = math.sin(dlat/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return 12742*math.asin(min(1, math.sqrt(max(0, value))))


def land_graph(cells):
    """Only edge-neighbour cells sharing actual clipped land connect; no sea jumps."""
    by_id = {c['id']: c for c in cells}
    areas = {key: connected_area(c) for key, c in by_id.items()}
    graph = {key: [] for key in by_id}
    for key, cell in sorted(by_id.items()):
        token = key.split(':')[-1]
        for neighbour in CellId.from_token(token).get_edge_neighbors():
            other = f's2:{neighbour.level()}:{neighbour.to_token()}'
            if other not in areas or other <= key:
                continue
            a, b = areas[key], areas[other]
            # Seam-safe shared land, not a bbox/centre test across the ocean.
            joined = a.intersection(b).length
            if a.bounds[0] < -170 or a.bounds[2] > 170:
                joined = max(joined, *(a.intersection(translate(b, xoff=x)).length for x in (-360,360)))
            if joined <= 1e-8:
                continue
            cost = max(1, distance(cell['properties']['anchor'], by_id[other]['properties']['anchor']))
            graph[key].append((other, cost))
            graph[other].append((key, cost))
    return graph


def connected_area(cell):
    """One connected land fragment per coarse cell; never use islands as bridges."""
    area = shape(cell['geometry'])
    if area.geom_type == 'Polygon':
        return area
    anchor = Point(cell['properties']['anchor'])
    return next(part for part in area.geoms if part.covers(anchor))


def sector(point):
    lon, lat = point
    if -170 <= lon <= -30:
        return 'north-america' if lat >= 7 else 'south-america'
    return 'other'


def permitted(capability, origin, point, rules):
    geography = rules['geography']
    if abs(point[1]) > geography['max_absolute_latitude'] or sector(origin) != sector(point):
        return False
    if capability == 'farming-potatoes' and sector(origin) == 'south-america':
        return Polygon(geography['potato_south_america_polygon']).covers(Point(point))
    if capability == 'farming-african-rice':
        return box(*geography['african_rice_bounds']).covers(Point(point))
    if capability in ('farming-maize','farming-squash') and sector(origin)=='north-america':
        boundary=geography['maize_north_america_boundary']
        return (origin[1]>=boundary)==(point[1]>=boundary)
    return True


def shortest_paths(graph, root, max_km, allowed):
    distances = {root: 0.0}
    queue = [(0.0, root)]
    while queue:
        cost, node = heapq.heappop(queue)
        if cost != distances[node]:
            continue
        for neighbour, step in graph[node]:
            candidate = cost+step
            if candidate > max_km or not allowed(neighbour) or candidate >= distances.get(neighbour, math.inf):
                continue
            distances[neighbour] = candidate
            heapq.heappush(queue, (candidate, neighbour))
    return distances


def arrival_offset(km, start, profile):
    """Piecewise scenario clock; no invented civil year zero or source precision."""
    rate = profile['km_per_year']
    transition = max(0, day_number(1500)-start)/DAYS_PER_YEAR
    early = min(km, transition*rate) if 'after_1500_km_per_year' in profile else km
    years = early/rate+(km-early)/profile.get('after_1500_km_per_year', rate)
    return math.ceil(years*DAYS_PER_YEAR)


def build_diffusion(cells, technology, graph=None, rules=None):
    rules = load_rules() if rules is None else rules
    require(rules['schema_version'] == 1, 'Unsupported diffusion rules')
    for profile in rules['profiles'].values():
        require(0 < profile['km_per_year'] <= 100 and 0 < profile['max_km'] <= 5000,
                'Invalid diffusion scenario parameters')
        require(0 < profile.get('after_1500_km_per_year',1) <= 100, 'Invalid later diffusion rate')
    by_id = {c['id']: c for c in cells}
    graph = land_graph(cells) if graph is None else graph
    index = {key: i for i, key in enumerate(sorted(by_id))}
    claims, skipped = [], []
    for record in sorted(technology['attestations'], key=lambda a: a['id']):
        if record['id'] in rules['excluded_seeds']:
            skipped.append({'id': record['id'], 'reason': rules['excluded_seeds'][record['id']]})
            continue
        coordinates = record['coordinates']
        root = cell_key(*coordinates)
        roots=[root] if root in by_id and connected_area(by_id[root]).covers(Point(coordinates)) else []
        context='source point within connected land fragment'
        if not roots and record.get('approximate'):
            vicinities=[shape(c['scope']['geometry']) for c in technology.get('coverage',[])
                        if c.get('seed')==record['id'] and c['id'].startswith('vicinity-') and c['scope']['kind']=='geometry']
            roots=[key for key,c in by_id.items() if any(connected_area(c).intersection(v).area>1e-9 for v in vicinities)]
            context='explicit curated vicinity of an approximate source/context index; source coordinates are unchanged'
        if not roots:
            skipped.append({'id': record['id'], 'reason': 'Outside authoritative clipped land cell; no mainland snapping.'})
            continue
        start = occurrence(record)['latest_exclusive']-1
        definitions = {c['id']: c for c in technology['capability_definitions'][record['package']]}
        # Each exact capability keeps its own provenance. Parent closure is added only for filtering.
        parents = {definitions[c].get('parent') for c in record['capabilities']}
        leaves = [c for c in record['capabilities'] if c not in parents]
        for capability in leaves:
            profile_id = rules['capability_profiles'].get(capability, rules['package_profiles'][record['package']])
            profile = rules['profiles'][profile_id]
            capabilities = [capability]
            while definitions[capabilities[-1]].get('parent'):
                capabilities.append(definitions[capabilities[-1]]['parent'])
            allowed = lambda key, cap=capability, origin=coordinates: permitted(cap, origin, by_id[key]['properties']['anchor'], rules)
            eligible=[key for key in roots if allowed(key)]
            if not eligible:
                skipped.append({'id': record['id'], 'capability': capability, 'reason': 'Outside configured introduction/domain guard.'})
                continue
            paths={}
            for root in eligible:
                for key,km in shortest_paths(graph,root,profile['max_km'],allowed).items():
                    paths[key]=min(km,paths.get(key,math.inf))
            arrivals = sorted([index[key], arrival_offset(km,start,profile)] for key,km in paths.items()
                              if key not in eligible and start+arrival_offset(km,start,profile) < year_bounds(2026)[1])
            if not arrivals:
                continue
            claims.append({'id': f'diffusion:{record["id"]}:{capability}', 'technology': record['package'],
                           'basis': 'connected spread scenario', 'evidence': record['id'],
                           'capabilities': capabilities, 'sources': record['sources'],
                           'effective_from': start, 'valid_to': None, 'method': rules['method'],
                           'profile': profile_id, 'source_context':context, 'arrivals': arrivals})
    report = {'method': rules['method'], 'meaning': rules['meaning'], 'profiles': rules['profiles'],
              'claims': len(claims), 'arrival_entries': sum(len(c['arrivals']) for c in claims),
              'land_edges': sum(len(v) for v in graph.values())//2,
              'isolated_cells': sum(not v for v in graph.values()),
              'by_package': dict(Counter(c['technology'] for c in claims)),
              'by_capability': dict(Counter(c['capabilities'][0] for c in claims)),
              'skipped': skipped, 'geography': rules['geography'], 'research': rules['research']}
    return claims, report
