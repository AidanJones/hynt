"""Pinned real-catchment pilot, retaining S2 and independent geometry provenance.

Normal builds are offline. Explicit refresh of the small upstream response:
    python -m pipeline.basins --fetch
Review the diff and pin the response SHA in the manifest before importing it.
"""
import hashlib
import heapq
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from pyproj import Geod, Transformer
from s2sphere import LatLng, LatLngRect, RegionCoverer
from shapely import transform
from shapely.geometry import Point, mapping, shape
from shapely.ops import unary_union
from shapely.strtree import STRtree

from pipeline.map_cells import cell_polygon
from pipeline.temporal import occurrence
from pipeline.validate import require

ROOT = Path(__file__).resolve().parents[1]
CURATED = ROOT / 'pipeline/curated'
MANIFEST = CURATED / 'basin-pilot.json'
GEOD = Geod(ellps='WGS84')
AREA = Transformer.from_crs(4326, 5070, always_xy=True).transform


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def load_basins(manifest_path=MANIFEST):
    manifest = json.loads(Path(manifest_path).read_text(encoding='utf-8'))
    raw = (CURATED / manifest['geometry_file']).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == manifest['geometry_sha256'], 'Basin geometry hash mismatch')
    data = json.loads(raw)
    ids = [f['properties']['huc12'] for f in data['features']]
    require(len(set(ids)) == len(ids) and set(ids) == set(manifest['selected_huc12']), 'Basin subset differs from review')
    for f in data['features']:
        require(shape(f['geometry']).is_valid and f['properties']['hutype'] == 'S', 'Pilot requires valid standard catchments')
    return manifest, data['features']


def basin_inputs():
    return [load_basins(path)[0] for path in [MANIFEST,CURATED/'wales-basins.json']]


def allowed_transition(a, b,upstream_factor=1.5):
    """No implied pass, sea link, sink traversal or cross-divide contact."""
    if a['hutype'] != 'S' or b['hutype'] != 'S':
        return None
    if a['huc12'] == b['huc12']:
        return 1.
    if a['tohuc'] == b['huc12']:
        return 1.  # relative downstream cost; not travel time
    if b['tohuc'] == a['huc12']:
        return upstream_factor  # explicitly hypothetical upstream friction
    return None


def fragments(features, level, area_transform=AREA):
    """Each basin/cell intersection is separate: an S2 cell cannot bridge a divide."""
    extent = unary_union([shape(f['geometry']) for f in features])
    west, south, east, north = extent.bounds
    cover = RegionCoverer()
    cover.min_level = cover.max_level = level
    candidates = cover.get_covering(LatLngRect.from_point_pair(LatLng.from_degrees(south, west), LatLng.from_degrees(north, east)))
    geometries=[shape(f['geometry']) for f in features]
    tree=STRtree(geometries)
    nodes = []
    for native in candidates:
        polygon = cell_polygon(native)
        denominator = transform(polygon, area_transform, interleaved=False).area
        for index in sorted(int(i) for i in tree.query(polygon,predicate='intersects')):
            f=features[index]
            part = polygon.intersection(geometries[index])
            if part.is_empty or part.area < 1e-10:
                continue
            pieces = [part] if part.geom_type == 'Polygon' else list(part.geoms)
            for i, piece in enumerate(pieces):
                if piece.geom_type != 'Polygon' or piece.area < 1e-10:
                    continue
                p = piece.representative_point()
                nodes.append({'id': f"s2:{level}:{native.to_token()}/{f['properties']['huc12']}/{i}",
                              'cell': f's2:{level}:{native.to_token()}', 'native': native,
                              'basin': f['properties'], 'geometry': piece, 'anchor': [p.x, p.y],
                              'cell_fraction': transform(piece, area_transform, interleaved=False).area / denominator})
    return nodes


def graph(nodes,upstream_factor=1.5,blocked_basins=()):
    tree = STRtree([n['geometry'] for n in nodes])
    edges = {n['id']: {} for n in nodes}
    for node in nodes:
        # Small numerical tolerance joins coincident S2/WBD boundaries, not gaps.
        area = node['geometry'].buffer(1e-9)
        for index in tree.query(area, predicate='intersects'):
            other = nodes[int(index)]
            if node['basin']['huc12'] in blocked_basins or other['basin']['huc12'] in blocked_basins:continue
            factor = allowed_transition(node['basin'], other['basin'],upstream_factor)
            if node['id'] == other['id'] or factor is None:
                continue
            if area.intersection(other['geometry']).length < 1e-6:
                continue  # no corner-only shortcut
            distance = GEOD.inv(*node['anchor'], *other['anchor'])[2] / 1000
            edges[node['id']][other['id']] = distance * factor
    return edges


def bounded_costs(edges, start, budget):
    queue = [(0., start)]
    best = {start: 0.}
    while queue:
        cost, key = heapq.heappop(queue)
        if cost != best[key]:
            continue
        for other, weight in edges[key].items():
            candidate = cost + weight
            if candidate <= budget and candidate < best.get(other, float('inf')):
                best[other] = candidate
                heapq.heappush(queue, (candidate, other))
    return best


def build_basin_reach(technology, land,manifest_path=MANIFEST,report_path=None):
    manifest, features = load_basins(manifest_path)
    area_transform=Transformer.from_crs(4326,manifest.get('area_crs',5070),always_xy=True).transform
    nodes = fragments(features, manifest['s2_level'],area_transform)
    edges = graph(nodes)
    a = next(a for a in technology['attestations'] if a['id'] == manifest['seed'])
    capabilities=manifest.get('capabilities',['paper-use'])
    require(a['package']==manifest.get('technology','paper') and set(capabilities)<=set(a.get('capabilities',[])), 'Catchment scenario must restrict seed capabilities')
    point = Point(a['coordinates'])
    seeds = [n for n in nodes if n['geometry'].covers(point)]
    require(len(seeds) == 1, 'Seed must lie in one reviewed basin fragment; never snap across a divide')
    costs = bounded_costs(edges, seeds[0]['id'], manifest['cost_budget_km'])
    selected = [n for n in nodes if n['id'] in costs]
    area = unary_union([n['geometry'] for n in selected]).intersection(land)
    # Full node membership is diagnostic, never projected onto whole global cells.
    report = {'schema_version': 1, 'source': manifest, 'nodes': len(nodes),
              'directed_edges': sum(map(len, edges.values())), 'reachable_fragments': len(selected),
              'reachable_basins': sorted({n['basin']['huc12'] for n in selected}),
              'membership': [{'id': n['id'], 's2_cell': n['cell'], 'basin': n['basin']['huc12'],
                              'fraction_of_full_s2_cell': round(n['cell_fraction'], 7),
                              'relative_cost_km': round(costs[n['id']], 3)} for n in selected],
              'meaning': 'Present-day catchment contact experiment, not a historical route, dated spread front, navigability claim or adoption probability.'}
    if report_path is None:report_path=ROOT/'atlas/data'/('wales-basin-pilot.json' if a['package']=='iron' else 'basin-pilot.json')
    Path(report_path).write_bytes(encode(report))
    claim={'id': f'basin:{a["id"]}', 'technology': a['package'], 'evidence': a['id'],
             'basis': 'catchment contact scenario', 'mechanism': manifest.get('mechanism','Paper supply through connected catchments · terrain pilot'),
             'capabilities': capabilities, 'effective_from': occurrence(a)['latest_exclusive'] - 1,
             'valid_to': None, 'sources': a['sources'], 'source_refs': manifest['sources'],
             'method': 'wbd-s2-fragment-contact-v1', 'display_geometry': mapping(area.simplify(.0001, preserve_topology=True)),
             'basins': report['reachable_basins'], 'cost_budget_km': manifest['cost_budget_km'],
             'terrain_revision': manifest['geometry_sha256'],
             'assumption': f"Present-day {manifest.get('terrain_label','USGS WBD')} catchments restrict an original S2 level {manifest['s2_level']} contact graph. Only adjacent fragments in the same catchment or connected by the source's downstream ID can link. The {manifest['cost_budget_km']} weighted-km budget and upstream multiplier 1.5 are uncalibrated scenario parameters, not dates or probabilities. Missing links and divides stop contact; no passes, river navigability or sea links are invented. Partial cells are clipped to catchments, never filled in their entirety. "+('Paper supply does not establish papermaking at other places.' if a['package']=='paper' else 'Iron-object circulation does not establish local smithing or smelting. Reservoir and industrial modifications mean current rivers are not an Iron Age reconstruction.')+' Present-day hydrology may differ from the source date. Retained history is not proof of continuing use.'}
    if manifest.get('river_file'):
        raw=(CURATED/manifest['river_file']).read_bytes()
        require(hashlib.sha256(raw).hexdigest()==manifest['river_sha256'],'River geometry hash mismatch')
        network=unary_union([shape(f['geometry']) for f in json.loads(raw)['features']]).intersection(area)
        claim['network_geometry']=mapping(network.simplify(.0001,preserve_topology=True))
        claim['attribution']=manifest['attribution']
    return [claim]


def build_all_basin_reach(technology,land):
    return build_basin_reach(technology,land)+build_basin_reach(technology,land,CURATED/'wales-basins.json')


def fetch():
    """Cache an upstream candidate response; this never changes the reviewed subset."""
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    params = {'where': "huc12 LIKE '02040203%'", 'outFields': 'huc12,name,tohuc,hutype,humod,areasqkm,loaddate,tnmid,sourceoriginator', 'outSR': 4326, 'f': 'geojson', 'returnGeometry': 'true'}
    url = manifest['service'] + '/query?' + urlencode(params)
    raw = urlopen(url, timeout=60).read()
    data = json.loads(raw)
    require(data.get('type') == 'FeatureCollection' and data['features'] and not data.get('exceededTransferLimit'), 'Incomplete basin download')
    path = ROOT / 'pipeline/raw/wbd-lower-schuylkill.json'
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(raw)
    print(f'Cached {len(raw)} bytes, SHA-256 {hashlib.sha256(raw).hexdigest()}; review before changing manifest.')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true')
    args = parser.parse_args()
    if args.fetch:
        fetch()
    else:
        load_basins()
        print('Reviewed catchment subset hash and IDs verified. Build with python -m pipeline.spread.')
