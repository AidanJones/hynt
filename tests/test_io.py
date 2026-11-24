"""Shared pipeline I/O.

Six modules used to open the manifest and re-read every packed chunk on their
own — about 4.6 seconds of duplicated decompression per build — and only one of
them checked that a boundary-spanning shape is identical in both chunks. These
tests hold the shared loader and writer to that contract.
"""
import json
from pathlib import Path

import pytest

from pipeline.io import iter_chunks, load_features, write_json
from pipeline.validate import ValidationError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'atlas/data'


def _feature(feature_id, x):
    return {'type': 'Feature', 'id': feature_id,
            'properties': {'id': feature_id, 'entity': 'Q1', 'from': -10, 'to': 10},
            'geometry': {'type': 'Polygon', 'coordinates': [[[x, 0], [x + 1, 0], [x + 1, 1], [x, 0]]]}}


def _fake_data(tmp_path, chunks):
    """Write a minimal packed data directory with the given chunk contents."""
    data = tmp_path / 'data'
    (data / 'polities').mkdir(parents=True)
    manifest = {'schema_version': 2, 'chunks': []}
    for index, features in enumerate(chunks):
        name = f'polities/chunk_{index}.geojson'
        (data / name).write_text(json.dumps({'type': 'FeatureCollection', 'features': features}), encoding='utf-8')
        manifest['chunks'].append({'from': index * 100, 'to': index * 100 + 100,
                                    'url': name, 'features': len(features)})
    (data / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    return data


def test_load_features_returns_every_distinct_packed_feature():
    features = load_features(DATA)
    manifest = json.loads((DATA / 'manifest.json').read_text(encoding='utf-8'))
    chunk_total = sum(chunk['features'] for chunk in manifest['chunks'])
    # A shape that spans a chunk boundary is duplicated between chunks, so the
    # distinct count is lower than the sum of the per-chunk counts.
    assert len(features) < chunk_total
    audit = json.loads((DATA / 'audit.json').read_text(encoding='utf-8'))
    assert len(features) == audit['features']


def test_load_features_reads_the_shipped_data_without_complaint():
    features = load_features(DATA)
    assert features
    assert all('geometry' in feature and 'properties' in feature for feature in features.values())
    assert all(key == feature['properties']['id'] for key, feature in features.items())


def test_identical_boundary_spanning_copies_are_accepted(tmp_path):
    same = _feature('polity:1', 0)
    data = _fake_data(tmp_path, [[same], [same]])
    assert len(load_features(data)) == 1


def test_inconsistent_boundary_spanning_copy_is_rejected(tmp_path):
    data = _fake_data(tmp_path, [[_feature('polity:1', 0)], [_feature('polity:1', 5)]])
    with pytest.raises(ValidationError):
        load_features(data)


def test_the_consistency_check_can_be_switched_off(tmp_path):
    data = _fake_data(tmp_path, [[_feature('polity:1', 0)], [_feature('polity:1', 5)]])
    assert len(load_features(data, check_consistency=False)) == 1


def test_iter_chunks_yields_each_chunk_with_its_features(tmp_path):
    data = _fake_data(tmp_path, [[_feature('a', 0)], [_feature('b', 5)]])
    chunks = list(iter_chunks(data))
    assert len(chunks) == 2
    assert [len(features) for _, features in chunks] == [1, 1]
    assert chunks[0][0]['url'].endswith('chunk_0.geojson')
    assert chunks[0][1][0]['properties']['id'] == 'a'


def test_iter_chunks_skips_chunks_the_predicate_rejects(tmp_path):
    """A rejected chunk must not be read at all."""
    data = _fake_data(tmp_path, [[_feature('a', 0)], [_feature('b', 5)]])
    read = []
    import pipeline.io as io
    original = io.read_collection

    def counting_read(path):
        read.append(path.name)
        return original(path)

    import pipeline.io as io
    io.read_collection = counting_read
    try:
        chunks = list(io.iter_chunks(data, only=lambda chunk: chunk['from'] == 0))
    finally:
        io.read_collection = original
    assert [chunk['from'] for chunk, _ in chunks] == [0]
    assert read == ['chunk_0.geojson']


def test_write_json_writes_compact_utf8(tmp_path):
    path = tmp_path / 'out.json'
    write_json(path, {'b': 1, 'a': 'ü'})
    assert path.read_text(encoding='utf-8') == '{"b":1,"a":"ü"}'


def test_write_json_refuses_nan(tmp_path):
    with pytest.raises(ValueError):
        write_json(tmp_path / 'nan.json', {'x': float('nan')})


def test_write_json_refuses_infinity(tmp_path):
    with pytest.raises(ValueError):
        write_json(tmp_path / 'inf.json', {'x': float('inf')})


def test_write_json_creates_missing_directories_and_round_trips(tmp_path):
    path = tmp_path / 'nested' / 'deeper' / 'out.json'
    write_json(path, {'a': [1, 2, {'b': None}]})
    assert json.loads(path.read_text(encoding='utf-8')) == {'a': [1, 2, {'b': None}]}


def test_write_json_can_indent_for_human_readable_reports(tmp_path):
    path = tmp_path / 'pretty.json'
    write_json(path, {'a': 1}, indent=2)
    assert '\n' in path.read_text(encoding='utf-8')
    assert json.loads(path.read_text(encoding='utf-8')) == {'a': 1}
