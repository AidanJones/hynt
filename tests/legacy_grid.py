"""The legacy five-degree reporting grid.

The S2 grid replaced this one. The grid and the ledger it produced are kept
here, with the tests that describe them, because they are the explicit
contract for the older reporting index and nothing in the shipped atlas is
built from them any more.
"""
from shapely.geometry import Point, box, mapping, shape

from pipeline.geo import LEGACY_GRID_STEP, cell_id, polygons_only, region_name
from pipeline.validate import require

STEP = LEGACY_GRID_STEP

#: A legacy cell smaller than this, in square degrees, is not worth keeping.
MINIMUM_CELL_AREA = 1e-5

#: A legacy cell only counts as affected when it overlaps the polity by more
#: than this, in square degrees.
MINIMUM_OVERLAP_AREA = 1e-6


def make_cells(land, step=STEP):
    require(step == STEP, 'Cell IDs and labels require the fixed five-degree grid')
    cells = []
    for south in range(-60, 90, step):
        for west in range(-180, 180, step):
            clipped = polygons_only(land.intersection(box(west, south, west + step, south + step)))
            if clipped.is_empty or clipped.area < MINIMUM_CELL_AREA: continue
            anchor = clipped.representative_point()
            region = region_name(anchor.x, anchor.y)
            def degree(n, positive, negative): return f'{abs(n)}°{positive if n >= 0 else negative}'
            label = f'{region} · {degree(west,"E","W")}–{degree(west+step,"E","W")}, {degree(south,"N","S")}–{degree(south+step,"N","S")}'
            cells.append({'type':'Feature', 'id':cell_id(west, south),
                          'properties':{'id':cell_id(west, south), 'name':label, 'region':region,
                                        'bounds':[west,south,west+step,south+step], 'anchor':[anchor.x,anchor.y]},
                          'geometry':mapping(clipped)})
    return cells


def build_ledger(cells, attestations, polities):
    """Each fact seeds only polities containing its anchor at its latest date.

    Inference never propagates through inferred cells or later territorial growth.
    Each inferred cell needs a non-zero-area intersection with that dated polity.
    The grid is a coarse reporting index, not a homogeneous adoption polygon.
    """
    geometries = {c['id']: shape(c['geometry']) for c in cells}
    facts = []
    inferred = []
    for a in sorted(attestations, key=lambda a:(a['date_to'],a['id'])):
        origin = cell_id(*a['coordinates'])
        require(origin in geometries, f"No land chunk for {a['id']}")
        facts.append({'cell':origin, 'attestation':a['id']})
        point = Point(a['coordinates'])
        year = a['date_to']
        candidates = [f for f in polities if f['properties']['from'] <= year < f['properties']['to']
                      and shape(f['geometry']).covers(point)]
        for f in sorted(candidates,key=lambda f:f['properties']['id']):
            p = f['properties']; geometry = shape(f['geometry'])
            affected = [cid for cid,g in geometries.items()
                        if g.intersects(geometry) and g.intersection(geometry).area > MINIMUM_OVERLAP_AREA]
            inferred.append({'attestation':a['id'], 'year':year, 'cells':affected,
                             'polity':{k:p[k] for k in ['id','entity','name','from','to','source_id'] if k in p},
                             'source':'cliopatria', 'wikipedia':p.get('wikipedia','')})
    return {'direct':facts,'inferred':inferred}
