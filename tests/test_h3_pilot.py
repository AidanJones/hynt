import json
from copy import deepcopy

import h3
import pytest
from shapely.geometry import Point, box, mapping

from pipeline.h3_pilot import (
    covering, h3_polygon, local_transition, neighbours, point_key,
    shortest_path, summarize, with_network,
)


def test_small_feature_is_not_lost_to_centroid_containment():
    target = box(-3.1201, 52.1000, -3.1199, 52.1002)
    assert not h3.geo_to_cells(mapping(target), 4)
    for system, resolution in [('h3', 4), ('s2', 8)]:
        cells = covering(target, target, system, resolution)
        assert cells and any(c['geometry'].covers(target.representative_point()) for c in cells)


def test_seam_cell_does_not_fill_the_other_side_of_the_world():
    cell = h3.latlng_to_cell(10, 179.99, 4)
    area = h3_polygon(cell)
    assert area.is_valid and area.area < 5
    assert area.covers(Point(179.99, 10))
    assert not area.covers(Point(0, 10))


def test_pentagons_and_logical_compaction_do_not_require_grid_distance():
    native = h3.get_pentagons(3)[0]
    assert len(neighbours('h3', native, 3)) == 5
    assert h3_polygon(native).is_valid
    parent = h3.latlng_to_cell(52, -3, 3)
    children = h3.cell_to_children(parent, 4)
    compacted = h3.compact_cells(children)
    assert set(h3.uncompact_cells(compacted, 4)) == set(children)
    assert any(h3_polygon(child).difference(h3_polygon(parent)).area > 1e-6 for child in children)


def test_barrier_pass_and_water_are_separate_from_grid_adjacency():
    land = box(-5, 51, -2, 54)
    barrier = {'x': -3.5, 'pass': [52.5, 52.7]}
    assert not local_transition([-4, 52], [-3, 52], land, barrier)
    assert local_transition([-4, 52.6], [-3, 52.6], land, barrier)
    islands = box(-5, 51, -4, 54).union(box(-3, 51, -2, 54))
    assert not local_transition([-4.5, 52], [-2.5, 52], islands)


@pytest.mark.parametrize('system,resolution', [('h3', 4), ('s2', 8)])
def test_maritime_link_is_explicit_dated_and_directional(system, resolution):
    points = [[-71.12, 42.37], [-.13, 51.5]]
    start, end = [point_key(system, resolution, p) for p in points]
    base = {start: {}, end: {}}
    network = [{'from': 1650, 'to': 2027, 'points': points, 'factor': .25, 'one_way': True}]
    assert shortest_path(base, start, end) is None
    assert shortest_path(with_network(base, network, system, resolution, 1649), start, end) is None
    linked = with_network(base, network, system, resolution, 1771)
    assert shortest_path(linked, start, end) > 0
    assert shortest_path(linked, end, start) is None
    assert shortest_path(with_network(base, network, system, resolution, 2027), start, end) is None
    assert base == {start: {}, end: {}}


def test_payload_preserves_original_source_and_dates_without_reanchoring(tmp_path):
    observation = {'id': 'outside', 'coordinates': [80, 30], 'date_from': 100, 'date_to': 200}
    case = {'id': 'sample', 'window': box(-3.3, 52, -3.1, 52.2), 'year': 1771,
            'evidence': [observation], 'sources': [{'url': 'https://example.org/source'}],
            'probes': [[-3.29, 52.01], [-3.11, 52.19]], 'network': [], 'barrier': None,
            'note': 'Test geometry; no new evidence.'}
    before = deepcopy(case)
    row = summarize(case, case['window'], case['window'], 'h3', 4, tmp_path)
    import gzip
    data = json.loads(gzip.decompress((tmp_path / row['payload']).read_bytes()))
    assert data['evidence'] == [observation]
    assert row['source_point_memberships'] == {'outside': False}
    assert all(not f['properties']['evidence_ids'] for f in data['features'])
    assert case == before
    if row['endpoint_collapsed']:
        assert all(value is None for value in row['cost_km_equivalent'].values())
