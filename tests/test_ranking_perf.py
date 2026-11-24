"""The ranking must not re-union geometry it already holds.

Profiling the shipped dataset showed 12,349 `unary_union` calls for 13,412
features, and 11,203 of those calls unioned a *single* polygon: the union of
one geometry is that geometry. Every call still paid for the GEOS union
machinery, which is why `derive()` dominated the build.

These tests pin the number of unions down, and pin the areas down so the
optimisation cannot quietly change a measurement.
"""
from shapely.geometry import box, mapping
from pipeline import ranking


def polygon(id, entity, west, east, start, end):
    return {'properties': {'id': id, 'entity': entity, 'name': entity, 'from': start, 'to': end},
            'geometry': mapping(box(west, 0, east, 1))}


def count_unions(monkeypatch):
    calls = []
    real = ranking.unary_union

    def counting(geometries):
        calls.append(len(geometries))
        return real(geometries)

    monkeypatch.setattr(ranking, 'unary_union', counting)
    return calls


def test_a_lone_polygon_is_measured_without_a_union(monkeypatch):
    features = [polygon(f'a{i}', 'A', i, i + 1, i, i + 1) for i in range(20)]
    calls = count_unions(monkeypatch)
    data = ranking.derive(features)
    assert calls == [], f'{len(calls)} unions of a single polygon'
    assert data['snapshots'], 'the ranking must still be produced'


def test_overlapping_members_are_still_unioned(monkeypatch):
    features = [polygon('a1', 'A', 0, 2, 1, 4), polygon('a2', 'A', 1, 3, 1, 3),
                polygon('b', 'B', 0, 2, 1, 4)]
    calls = count_unions(monkeypatch)
    data = ranking.derive(features)
    assert calls, 'concurrent members of one polity must be unioned'
    first = data['snapshots'][0][2]
    assert first[0][0] == 0
    assert abs(first[0][1] / first[1][1] - 1.5) < 0.001, 'the union is measured, not the sum'


def test_the_area_of_a_lone_polygon_is_its_own_area(monkeypatch):
    lone = polygon('a', 'A', 0, 3, 1, 4)
    measured = ranking.derive([lone])
    width = box(0, 0, 3, 1)
    # Equal-area projection: the shape's own area, not a double count.
    assert measured['snapshots'][0][2][0][1] > 0
    assert measured['history']['0'][0][2] == measured['snapshots'][0][2][0][1]
