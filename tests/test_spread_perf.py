"""Claim building must parse each polity geometry once, not once per attestation.

`build_claims()` re-parsed every polity polygon inside the attestation loop.
The review estimated 13,412 features times 35 attestations, about 56 seconds
of a build; measuring it showed the year filter already skips the polities that
are not alive, so the real cost was about 0.6 seconds of the 1.0-second call.
Parsing each polygon at most once still removes the repeated work and the
per-year scan, and the claims are unchanged.
"""
from shapely.geometry import box, mapping
from pipeline import spread
from pipeline.map_cells import cell_key


def polity(id, west, east, start, end):
    return {'properties': {'id': id, 'entity': id, 'name': id, 'from': start, 'to': end},
            'geometry': mapping(box(west, 1, east, 4))}


def count_parses(monkeypatch):
    calls = []
    real = spread.shape

    def counting(geometry):
        calls.append(geometry)
        return real(geometry)

    monkeypatch.setattr(spread, 'shape', counting)
    return calls


def test_each_polity_geometry_is_parsed_once(monkeypatch):
    cells = [{'id': cell_key(2, 2), 'geometry': mapping(box(1, 1, 9, 4))},
             {'id': cell_key(17, 2), 'geometry': mapping(box(11, 1, 19, 4))}]
    polities = [polity(f'p{i}', 1, 9, -100, 100) for i in range(6)]
    facts = [{'id': f'a{i}', 'package': 'writing', 'coordinates': [2, 2],
              'date_from': -10, 'date_to': 10, 'sources': ['source']} for i in range(3)]
    calls = count_parses(monkeypatch)
    claims, _ = spread.build_claims(cells, {'attestations': facts}, polities)
    assert len(calls) <= len(cells) + len(polities) + 2, f'{len(calls)} geometry parses'
    assert claims, 'claims must still be produced'


def test_the_claims_are_unchanged_by_the_hoist(monkeypatch):
    cells = [{'id': cell_key(2, 2), 'geometry': mapping(box(1, 1, 9, 4))},
             {'id': cell_key(17, 2), 'geometry': mapping(box(11, 1, 19, 4))}]
    polities = [polity('current', 1, 9, -1, 11), polity('future', 1, 19, 11, 100),
                polity('neighbour', 6, 19, 1, 100)]
    fact = {'id': 'a', 'package': 'writing', 'coordinates': [2, 2],
            'date_from': -10, 'date_to': 10, 'sources': ['source']}
    claims, sets = spread.build_claims(cells, {'attestations': [fact]}, polities)
    models = [c for c in claims if c['basis'] == 'polity assumption']
    assert len(models) == 1 and models[0]['polity']['id'] == 'current'
    assert sets[models[0]['target']] == [cell_key(2, 2)]
