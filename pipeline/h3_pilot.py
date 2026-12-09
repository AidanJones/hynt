"""Offline S2/H3 connectivity experiment; never writes published atlas data.

Run: python -m pipeline.h3_pilot
Install pipeline/requirements-dev.txt first. Terrain barriers below are explicit
test fixtures, not imported historical terrain or calibrated diffusion speeds.
"""
import argparse
import gzip
import hashlib
import heapq
import json
from pathlib import Path
from statistics import mean, median
from time import perf_counter

import h3
from pyproj import Geod, Transformer
from s2sphere import CellUnion, LatLng, LatLngRect, RegionCoverer
from shapely import make_valid, transform
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box, mapping, shape
from shapely.ops import unary_union

from pipeline.geo import polygons_only, round_coords
from pipeline.map_cells import cell_key, cell_polygon
from pipeline.technologies import load_curated

ROOT = Path(__file__).resolve().parents[1]
GEOD = Geod(ellps='WGS84')
SPHERE = Geod(a=6371007.180918475, b=6371007.180918475)
PROJECT = Transformer.from_crs(4326, 6933, always_xy=True).transform
VARIANTS = [('s2', level) for level in (6, 7, 8, 9)] + [('h3', res) for res in (3, 4, 5)]


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()


def packed(value):
    return gzip.compress(encode(value), mtime=0)


def area_km2(geometry):
    return transform(geometry, PROJECT, interleaved=False).area / 1e6


def h3_polygon(native):
    """Split seam-crossing cells rather than drawing a polygon across the globe."""
    ring = []
    boundary = [(lon, lat) for lat, lon in h3.cell_to_boundary(native)]
    sampled = []
    for a, b in zip(boundary, boundary[1:] + boundary[:1], strict=True):
        sampled.extend([a, *SPHERE.npts(*a, *b, 3)])
    for lon, lat in sampled:
        if ring:
            while lon - ring[-1][0] > 180:
                lon -= 360
            while lon - ring[-1][0] < -180:
                lon += 360
        ring.append((lon, lat))
    polygon = make_valid(Polygon(ring))
    return polygons_only(unary_union([
        translate(polygon, xoff=shift).intersection(box(-180, -90, 180, 90))
        for shift in (-360, 0, 360)
    ]))


def candidate_cells(target, system, resolution):
    if system == 'h3':
        # Explicit conservative candidate policy, then exact planar intersection.
        # This experimental API is pinned to h3==4.5.1 in development requirements.
        candidates = h3.h3shape_to_cells_experimental(h3.geo_to_h3shape(mapping(target)), resolution, 'bbox_overlap')
        return sorted(candidates)
    ids = {}
    pieces = list(target.geoms) if target.geom_type == 'MultiPolygon' else [target]
    for piece in pieces:
        w, s, e, n = piece.bounds
        cover = RegionCoverer()
        cover.min_level = cover.max_level = resolution
        cover.max_cells = 100000
        rectangle = LatLngRect.from_point_pair(LatLng.from_degrees(s, w), LatLng.from_degrees(n, e))
        for cell in cover.get_covering(rectangle):
            ids[cell.to_token()] = cell
    return [ids[key] for key in sorted(ids)]


def point_key(system, resolution, coordinates):
    lon, lat = coordinates
    if system == 'h3':
        return f'h3:{resolution}:{h3.latlng_to_cell(lat, lon, resolution)}'
    return cell_key(lon, lat, resolution)


def neighbours(system, native, resolution, corners=False):
    if system == 'h3':
        return [f'h3:{resolution}:{other}' for other in h3.grid_disk(native, 1) if other != native]
    adjacent = native.get_all_neighbors(resolution) if corners else native.get_edge_neighbors()
    return sorted({f's2:{resolution}:{other.to_token()}' for other in adjacent})


def covering(target, land, system, resolution):
    cells = []
    for native in candidate_cells(target, system, resolution):
        polygon = h3_polygon(native) if system == 'h3' else cell_polygon(native)
        if polygon.intersection(target).area <= 1e-9:
            continue
        clipped = polygons_only(make_valid(polygon.intersection(land)))
        if clipped.is_empty:
            continue
        token = native if system == 'h3' else native.to_token()
        anchor = clipped.representative_point()
        cells.append({'id': f'{system}:{resolution}:{token}', 'native': native,
                      'geometry': clipped, 'anchor': [anchor.x, anchor.y], 'full_area': area_km2(polygon)})
    return cells


def local_transition(a, b, land, barrier=None):
    segment = LineString([a, b])
    if not land.covers(segment):
        return False
    if barrier:
        crossing = segment.intersection(LineString([(barrier['x'], -89), (barrier['x'], 89)]))
        if not crossing.is_empty:
            if crossing.bounds[1] < barrier['pass'][0] or crossing.bounds[3] > barrier['pass'][1]:
                return False
    return True


def distance_km(a, b):
    return GEOD.inv(*a, *b)[2] / 1000


def graph(cells, system, resolution, land, barrier=None, corners=False):
    lookup = {cell['id']: cell for cell in cells}
    edges = {key: {} for key in lookup}
    # There is no implied coastal/overseas contact: explicit network links add it.
    for cell in cells:
        for other_id in neighbours(system, cell['native'], resolution, corners):
            if other_id not in lookup:
                continue
            a, b = cell['anchor'], lookup[other_id]['anchor']
            if local_transition(a, b, land, barrier):
                edges[cell['id']][other_id] = distance_km(a, b)
    return edges


def shortest_path(edges, start, end):
    if start not in edges or end not in edges:
        return None
    queue = [(0., start)]
    best = {start: 0.}
    while queue:
        cost, key = heapq.heappop(queue)
        if cost != best[key]:
            continue
        if key == end:
            return cost
        for other, weight in edges[key].items():
            candidate = cost + weight
            if candidate < best.get(other, float('inf')):
                best[other] = candidate
                heapq.heappush(queue, (candidate, other))
    return None


def with_network(edges, network, system, resolution, year):
    result = {key: dict(value) for key, value in edges.items()}
    for link in network:
        if not link['from'] <= year < link['to']:
            continue
        start, end = (point_key(system, resolution, p) for p in link['points'])
        if start not in result or end not in result:
            continue
        # Cost is an illustrative relative transport weight, not time or an arrival date.
        weight = distance_km(*link['points']) * link['factor']
        result[start][end] = weight
        if not link.get('one_way', False):
            result[end][start] = weight
    return result


def cases(technology, trades):
    records = {a['id']: a for a in technology['attestations']}
    route = next(r for r in trades['routes'] if r['id'] == 'silk-tianshan')
    return [
        {'id': 'wales', 'window': box(-5.5, 51.3, -2.5, 53.6), 'year': 1771,
         'evidence': [records['iron-llyn-fawr'], records['iron-llyn-cerrig']],
         'sources': [technology['sources'][sid] for sid in records['iron-llyn-fawr']['sources']],
         'probes': [[-3.95, 52.3], [-3.1, 52.3]], 'network': [],
         'barrier': {'x': -3.6, 'pass': [52.6, 52.9]},
         'note': 'Synthetic north/south divide and pass, NOT imported Welsh terrain. Iron sites are provenance context; the probes are test locations, not new finds.'},
        {'id': 'silk', 'window': box(74, 40, 84, 44), 'year': 800,
         'evidence': [records['paper-china-report']],
         'sources': [trades['sources'][sid] for sid in route['sources']],
         'probes': [[80.27, 41.17], [74.6, 42.87]], 'barrier': None,
         'network': [{'id': route['id'], 'from': route['from'], 'to': route['to'],
                      'points': [[80.27, 41.17], [74.6, 42.87]], 'factor': .25}],
         'note': 'Aksu to Chuy route vertices, from the curated schematic network. Chinese paper evidence remains outside this window; it is NOT moved to a route stop. Route exposure is not adoption.'},
        {'id': 'atlantic', 'window': unary_union([box(-72, 41, -70, 43), box(-1, 50.5, 1.5, 52.5)]),
         'year': 1771, 'evidence': [records['math-harvard-colonial']],
         'sources': [technology['sources']['harvard-colonial-maths']],
         'probes': [[-71.12, 42.37], [-.13, 51.5]], 'barrier': None,
         'network': [{'id': 'atlantic-test-link', 'from': 1650, 'to': 2027,
                      'points': [[-71.12, 42.37], [-.13, 51.5]], 'factor': .25}],
         'note': 'Harvard-area and London port-region test connection, not a reconstructed voyage. The 1650 boundary and weight are scenario parameters. Two local grids plus one explicit sea link; no full-ocean fine grid.'},
    ]


def summarize(case, target, land, system, resolution, output):
    started = perf_counter()
    cells = covering(target, land, system, resolution)
    cover_seconds = perf_counter() - started
    if not cells:
        raise ValueError(f'No cells for {case["id"]}/{system}/{resolution}')
    covered = unary_union([cell['geometry'] for cell in cells])
    graph_started = perf_counter()
    edges = graph(cells, system, resolution, land)
    graph_seconds = perf_counter() - graph_started
    blocked = graph(cells, system, resolution, land, case['barrier']) if case['barrier'] else edges
    linked = with_network(blocked, case['network'], system, resolution, case['year'])
    start, end = (point_key(system, resolution, p) for p in case['probes'])
    costs = {'local': shortest_path(edges, start, end), 'barrier': shortest_path(blocked, start, end),
             'network': shortest_path(linked, start, end)}
    if start == end:
        costs = {key: None for key in costs}  # No claim about movement within an unresolved cell.
    times = []
    for _ in range(5):
        t = perf_counter()
        shortest_path(linked, start, end)
        times.append((perf_counter() - t) * 1000)
    evidence_keys = {a['id']: point_key(system, resolution, a['coordinates']) for a in case['evidence']}
    features = []
    for cell in cells:
        display = mapping(cell['geometry'].simplify(.01, preserve_topology=True))
        display['coordinates'] = round_coords(display['coordinates'])
        features.append({'type': 'Feature', 'id': cell['id'], 'properties': {
            'id': cell['id'], 'case': case['id'], 'system': system, 'resolution': resolution,
            'evidence_ids': ','.join(key for key, value in evidence_keys.items() if value == cell['id']),
            'claim_kind': 'experimental contact cell; not observed adoption',
        }, 'geometry': mapping(make_valid(shape(display)))})
    payload = {'type': 'FeatureCollection', 'features': features,
               'evidence': case['evidence'], 'sources': case['sources'], 'note': case['note'],
               'bounds': list(case['window'].bounds), 'probes': case['probes']}
    content = packed(payload)
    filename = f'{case["id"]}-{system}-{resolution}.json.gz'
    (output / filename).write_bytes(content)
    native = [cell['native'] for cell in cells]
    compact = (sorted(h3.compact_cells(native)) if system == 'h3'
               else [c.to_token() for c in CellUnion(native).cell_ids()])
    member_ids = [cell['id'] for cell in cells]
    result = {'case': case['id'], 'system': system, 'resolution': resolution, 'cells': len(cells),
              'mean_full_cell_km2': round(mean(c['full_area'] for c in cells), 2),
              'target_km2': round(area_km2(target), 2),
              'overcoverage_km2': round(area_km2(covered.difference(target)), 3),
              'missing_target_km2': round(area_km2(target.difference(covered)), 3),
              'geometry_gzip_bytes': len(content), 'members_gzip_bytes': len(packed(member_ids)),
              'compact_logical_members': len(compact), 'compact_members_gzip_bytes': len(packed(compact)),
              'graph_gzip_bytes': len(packed(edges)), 'directed_local_edges': sum(map(len, edges.values())),
              'cost_km_equivalent': {k: None if v is None else round(v, 3) for k, v in costs.items()},
              'query_median_ms': round(median(times), 4),
              'endpoint_collapsed': start == end, 'missing_probe_cells': sum(k not in edges for k in (start, end)),
              'probe_distance_km': round(distance_km(*case['probes']), 3),
              'source_point_memberships': {key: value in edges for key, value in evidence_keys.items()},
              'build_seconds': round(perf_counter() - started, 4),
              'cover_build_seconds': round(cover_seconds, 4), 'local_graph_build_seconds': round(graph_seconds, 4),
              'payload': filename, 'sha256': hashlib.sha256(content).hexdigest()}
    if system == 's2':
        diagonal = graph(cells, system, resolution, land, case['barrier'], corners=True)
        linked_diagonal = with_network(diagonal, case['network'], system, resolution, case['year'])
        diagonal_times = []
        for _ in range(5):
            query_started = perf_counter()
            shortest_path(linked_diagonal, start, end)
            diagonal_times.append((perf_counter() - query_started) * 1000)
        result['corner_neighbour_comparison'] = {
            'directed_edges': sum(map(len, diagonal.values())),
            'graph_gzip_bytes': len(packed(diagonal)),
            'cost_km_equivalent': None if start == end else shortest_path(linked_diagonal, start, end),
            'query_median_ms': round(median(diagonal_times), 4),
        }
    if system == 'h3':
        centre_ids = set(h3.geo_to_cells(mapping(target), resolution))
        centre_geometry = unary_union([h3_polygon(n) for n in centre_ids])
        result['centroid_fill_missing_km2'] = round(area_km2(target.difference(centre_geometry)), 3)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, default=ROOT / 'test-results/h3-pilot')
    parser.add_argument('--report', type=Path, default=ROOT / 'benchmarks/h3-connectivity-pilot.json')
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    raw = (ROOT / 'atlas/data/land.geojson').read_bytes()
    land = unary_union([shape(f['geometry']) for f in json.loads(raw)['features']])
    technology = load_curated()
    trades = json.loads((ROOT / 'pipeline/curated/trade-routes.json').read_text(encoding='utf-8'))
    rows = []
    catalogue = cases(technology, trades)
    for case in catalogue:
        target = land.intersection(case['window'])
        # Limit clipping/graph work to this window plus enough margin for coarse cells.
        w, s, e, n = case['window'].bounds
        local_land = land.intersection(box(w - 4, s - 4, e + 4, n + 4))
        for system, resolution in VARIANTS:
            row = summarize(case, target, local_land, system, resolution, args.out_dir)
            rows.append(row)
            print(f'{case["id"]} {system}:{resolution}: {row["cells"]} cells, {row["geometry_gzip_bytes"]} gzip bytes', flush=True)
    report = {'schema_version': 1, 'h3_version': h3.__version__,
              'land_sha256': hashlib.sha256(raw).hexdigest(),
              'scope': 'Regional derived-grid experiment. Synthetic Welsh barrier/pass and illustrative transport costs; no historical spread accuracy or phone-hardware certification.',
              'membership': 'Conservative candidates then positive-area intersection; present-day land mask; source evidence unchanged. H3 candidate API is experimental and pinned.',
              'geometry': 'Both systems sample spherical edges and use the production display simplification of 0.01 degrees and 4-decimal rounding. Reported uncovered slivers measure the remaining geometric approximation.',
              'cases': [{'id': c['id'], 'note': c['note']} for c in catalogue], 'rows': rows}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
