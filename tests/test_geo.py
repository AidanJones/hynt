"""The geometry helpers and their thresholds should have one home.

The coordinate rounding and the "keep only the polygonal parts" rule were
written out in three modules. The map-cell copy of the rounding helper was
defined inside a loop, so it was rebuilt for every partition, and it lacked
the float guard the packaging copy had. The meaningful-area thresholds were
bare magic numbers in four places, so two of them had already drifted apart.
"""
from pathlib import Path

import pytest
from shapely.geometry import GeometryCollection, LineString, Point, box

from pipeline import geo

ROOT = Path(__file__).resolve().parents[1]

PIPELINE_MODULES = ('build.py', 'map_cells.py', 'reach.py', 'technology_regions.py')


def read(module):
    return (ROOT / 'pipeline' / module).read_text(encoding='utf-8')


def test_round_coords_rounds_every_number_in_a_nested_structure():
    assert geo.round_coords([[1.123456, 2.0], [3.0, 4.987654]]) == [[1.1235, 2.0], [3.0, 4.9877]]


def test_round_coords_leaves_integers_alone():
    assert geo.round_coords([1, 2, 3]) == [1, 2, 3]
    assert all(isinstance(value, int) for value in geo.round_coords([1, 2, 3]))


def test_round_coords_keeps_the_precision_it_is_given():
    assert geo.round_coords([1.123456789], 6) == [1.123457]


def test_polygons_only_keeps_the_polygonal_parts():
    geometry = GeometryCollection([box(0, 0, 1, 1), LineString([(0, 0), (1, 1)])])
    kept = geo.polygons_only(geometry)
    assert kept.geom_type in ('Polygon', 'MultiPolygon')
    assert kept.area == 1


def test_polygons_only_returns_a_polygon_unchanged():
    square = box(0, 0, 1, 1)
    assert geo.polygons_only(square) is square


def test_polygons_only_leaves_a_point_alone():
    point = Point(0, 0)
    assert geo.polygons_only(point).is_empty


def test_cell_id_clamps_the_outer_endpoints():
    assert geo.cell_id(180, 90) == '71:29'
    assert geo.cell_id(-180, -60) == '0:0'


def test_cell_id_names_the_half_open_bin():
    assert geo.cell_id(7, 2) == '37:12'


def test_region_name_returns_a_navigation_group():
    assert geo.region_name(2, 48) == 'Europe'
    assert geo.region_name(-100, 40) == 'North America'


def test_the_thresholds_are_named_rather_than_magic_numbers():
    assert geo.MINIMUM_CELL_AREA > 0
    assert geo.MINIMUM_OVERLAP_KM2 > 0
    assert geo.COORDINATE_PRECISION == 4


@pytest.mark.parametrize('module', ('build.py', 'map_cells.py', 'reach.py'))
def test_the_pipeline_modules_use_the_shared_helpers(module):
    source = read(module)
    assert 'from pipeline.geo import' in source, (
        f'pipeline/{module} still keeps its own copy of the geometry helpers')


def test_the_regional_module_keeps_no_helpers_of_its_own():
    source = read('technology_regions.py')
    for helper in ('def polygons_only', 'def cell_id', 'def region_name', 'def make_cells'):
        assert helper not in source, f'technology_regions.py still defines {helper}'


def test_the_legacy_grid_is_not_shipped_as_production_code():
    """The v1 five-degree grid is only used by the tests that describe it."""
    source = read('technology_regions.py')
    assert 'def make_cells' not in source, 'the v1 grid is still in the production module'
    assert 'def build_ledger' not in source, 'the v1 ledger is still in the production module'


def test_the_v1_grid_lives_with_the_tests():
    assert (ROOT / 'tests' / 'legacy_grid.py').exists(), 'the v1 grid has no home with the tests'
