import copy
import json
from pathlib import Path

import pytest
from shapely.geometry import Point, box, shape

from pipeline.basins import allowed_transition, bounded_costs, build_basin_reach, load_basins
from pipeline.technologies import load_curated
from pipeline.temporal import occurrence

ROOT = Path(__file__).resolve().parents[1]


def test_real_subset_is_pinned_and_preserves_downstream_identifiers():
    manifest, features = load_basins()
    assert len(features) == 9 and manifest['upstream_response_sha256']
    assert all(f['properties']['sourceoriginator'] == 'Natural Resources and Conservation Service and U.S. Geological Survey' for f in features)
    lower = next(f for f in features if f['properties']['huc12'] == '020402030902')
    assert shape(lower['geometry']).covers(Point(-75.18, 40.03))
    assert lower['properties']['tohuc'] == '020402031007'


def test_same_cell_cannot_cross_a_divide_or_a_closed_or_unknown_basin():
    a = {'huc12': 'a', 'tohuc': 'b', 'hutype': 'S'}
    b = {'huc12': 'b', 'tohuc': 'external', 'hutype': 'S'}
    assert allowed_transition(a, b) == 1
    assert allowed_transition(b, a) == 1.5
    assert allowed_transition(a, {**b, 'huc12': 'other'}) is None
    assert allowed_transition(a, {**b, 'hutype': 'C'}) is None
    assert bounded_costs({'a': {'b': 2}, 'b': {'c': 3}, 'c': {}}, 'a', 4) == {'a': 0, 'b': 2}


def test_pilot_waits_for_seed_retains_partial_cells_and_never_infers_manufacture():
    tech = load_curated()
    claims = build_basin_reach(tech, box(-180, -90, 180, 90))
    claim = claims[0]
    a = next(a for a in tech['attestations'] if a['id'] == claim['evidence'])
    assert claim['effective_from'] == occurrence(a)['latest_exclusive'] - 1
    assert claim['capabilities'] == ['paper-use'] and claim['source_refs']
    report = json.loads((ROOT/'atlas/data/basin-pilot.json').read_text())
    assert 1 < report['reachable_fragments'] < report['nodes']
    assert report['reachable_basins'] == ['020402030901', '020402030902', '020402031007', '020402031008']
    assert all(0 < m['fraction_of_full_s2_cell'] <= 1.000001 for m in report['membership'])
    assert any(m['fraction_of_full_s2_cell'] < .5 for m in report['membership'])
    bad = copy.deepcopy(tech)
    next(a for a in bad['attestations'] if a['id'] == claim['evidence'])['coordinates'] = [-3, 52]
    with pytest.raises(ValueError, match='never snap'):
        build_basin_reach(bad, box(-180, -90, 180, 90))
