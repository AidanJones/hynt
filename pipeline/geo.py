"""Shared geometry helpers and the thresholds the pipeline measures by.

The coordinate rounding and the "keep only the polygonal parts" rule were
written out in three modules. The map-cell copy of the rounding helper was
defined inside a loop, so it was rebuilt for every partition, and it lacked
the float guard the packaging copy had. The meaningful-area thresholds were
bare magic numbers in four places, and two of them had already drifted apart.
"""
import math

from shapely.ops import unary_union

#: The number of decimal places the published coordinates are rounded to.
COORDINATE_PRECISION = 4

#: A cell whose overlap with the land is smaller than this, in square
#: degrees, is not worth shipping.
MINIMUM_CELL_AREA = 1e-9

#: Two shapes are only reported as overlapping above this area, in square
#: kilometres.
MINIMUM_OVERLAP_KM2 = 1

#: The size, in degrees, of the legacy reporting grid. The S2 grid replaced
#: it; the cell identifier survives as a label on the published cells.
LEGACY_GRID_STEP = 5


def round_coords(value, precision=COORDINATE_PRECISION):
    """Round every number in a nested coordinate structure."""
    if isinstance(value, (list, tuple)):
        return [round_coords(item, precision) for item in value]
    return round(value, precision) if isinstance(value, float) else value


def polygons_only(geometry):
    """Keep only the polygonal parts of a geometry."""
    if geometry.geom_type in ('Polygon', 'MultiPolygon'):
        return geometry
    return unary_union([polygons_only(part) for part in getattr(geometry, 'geoms', [])])


def cell_id(lon, lat):
    """The legacy reporting cell that contains a point.

    The bins are half-open, with the north and east outer endpoints
    clamped, so every point on the globe has a cell.
    """
    x = min(71, max(0, math.floor((lon + 180) / LEGACY_GRID_STEP)))
    y = min(29, max(0, math.floor((lat + 60) / LEGACY_GRID_STEP)))
    return f'{x}:{y}'


def region_name(lon, lat):
    """Navigation groups only: these names do not claim historical boundaries."""
    if lon < -30:
        return 'South America' if lat < 10 else 'Mesoamerica & Caribbean' if lat < 25 else 'North America'
    if lon < 55 and lat < 37:
        return 'North Africa' if lat >= 20 and lon < 35 else 'Africa' if lat < 20 else 'West Asia'
    if lon < 40 and lat >= 37: return 'Europe'
    if lon < 65 and lat < 45: return 'West Asia'
    if 65 <= lon < 95 and 0 <= lat < 40: return 'South Asia'
    if 95 <= lon < 145 and lat >= 20: return 'East Asia' if lat < 55 else 'Central & North Asia'
    if 40 <= lon < 145 and lat >= 40: return 'Central & North Asia'
    if 95 <= lon < 135 and -10 <= lat < 20: return 'Southeast Asia'
    return 'Oceania & Pacific'
