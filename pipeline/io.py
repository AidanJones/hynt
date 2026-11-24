"""Shared input and output helpers for the data pipeline.

Loading every packed era chunk is the single most expensive read in the build.
Six modules used to do it independently — about 4.6 seconds of duplicated
decompression each — and only one of them checked that a shape spanning a chunk
boundary is identical in both chunks. ``load_features`` does the work once and
applies the consistency check everywhere.
"""
import json
from pathlib import Path

from pipeline.package import read_collection
from pipeline.validate import ValidationError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'atlas/data'


def load_manifest(data=DATA):
    """Read the packed manifest."""
    return json.loads((Path(data) / 'manifest.json').read_text(encoding='utf-8'))


def iter_chunks(data=DATA, manifest=None, only=None):
    """Yield ``(chunk, features)`` for each packed chunk, in manifest order.

    ``only`` is an optional predicate on the chunk. A chunk it rejects is not
    read at all, which matters when only a few eras are needed.
    """
    data = Path(data)
    manifest = manifest if manifest is not None else load_manifest(data)
    for chunk in manifest['chunks']:
        if only is not None and not only(chunk):
            continue
        yield chunk, read_collection(data / chunk['url'])['features']


def load_features(data=DATA, manifest=None, check_consistency=True):
    """Load every packed polity feature, keyed by its feature id.

    A shape that spans a chunk boundary is duplicated between chunks; the two
    copies must be identical. ``check_consistency`` rejects a divergence
    instead of silently keeping one of them.
    """
    data = Path(data)
    manifest = manifest if manifest is not None else load_manifest(data)
    features = {}
    for chunk in manifest['chunks']:
        for feature in read_collection(data / chunk['url'])['features']:
            key = feature['properties']['id']
            existing = features.get(key)
            if existing is not None and check_consistency and existing != feature:
                raise ValidationError(
                    f"Inconsistent boundary-spanning copy of {key} in {chunk['url']}")
            features[key] = feature
    return features


def write_json(path, value, indent=None):
    """Write UTF-8 JSON, refusing NaN and Infinity.

    ``allow_nan=False`` keeps a non-finite number out of a shipped data file.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    separators = (',', ': ') if indent else (',', ':')
    path.write_text(
        json.dumps(value, ensure_ascii=False, separators=separators, indent=indent, allow_nan=False),
        encoding='utf-8')
