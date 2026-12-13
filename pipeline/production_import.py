"""Reproduce normalized series from checksum-pinned cached public downloads.

Use --fetch to retrieve missing inputs. A changed provider response is rejected;
review the source and its pins deliberately before updating the catalogue.
"""
import argparse
import copy
import csv
import hashlib
import json
import math
import urllib.request
from pathlib import Path

from pipeline.production import CURATED, ROOT
from pipeline.validate import require


def rebuild(snapshot, folder, fetch=False):
    result = copy.deepcopy(snapshot)
    cache = {}
    for series in result['series']:
        if not series.get('raw_input'):
            continue  # Selected, manually reviewed industrial facts retain their citations.
        key = series['raw_input']
        pin = snapshot['raw_inputs'][key]
        if key not in cache:
            for ext, digest in [('csv', 'sha256'), ('metadata.json', 'metadata_sha256')]:
                path = folder/f'{key}.{ext}'
                if not path.exists() and fetch:
                    url = pin.get('metadata_url') if ext == 'metadata.json' else pin['url']
                    url = url or pin['url'].replace('.csv', '.metadata.json')
                    request = urllib.request.Request(url, headers={'User-Agent': 'HyntAtlasResearch/1.0'})
                    with urllib.request.urlopen(request, timeout=60) as response:
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_bytes(response.read())
                raw = path.read_bytes()
                require(hashlib.sha256(raw).hexdigest() == pin[digest], f'{key}: changed {ext}; review before importing')
                if ext == 'csv':
                    cache[key] = list(csv.DictReader(raw.decode('utf-8').splitlines()))
        values = {}
        for row in cache[key]:
            code, year = row.get('Code', row.get('code')), int(row.get('Year', row.get('year')))
            if len(code) != 3 or not 1961 <= year <= 2024 or not row[series['column']]:
                continue
            value = float(row[series['column']])
            require(math.isfinite(value) and value >= 0, f'{key}: invalid stock/production value')
            values.setdefault(code, []).append([year, value])
        series['values'] = values
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--output', type=Path, default=CURATED/'production-observations.json')
    args = parser.parse_args()
    require((ROOT/'atlas').resolve() not in args.output.resolve().parents, 'Research input must stay outside the viewer')
    source = json.loads((CURATED/'production-observations.json').read_text(encoding='utf-8'))
    result = rebuild(source, ROOT/'pipeline/raw/production', args.fetch)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, ensure_ascii=False, separators=(',', ':'))+'\n').encode('utf-8'))
    print(f'Reproduced {len(result["series"])} reviewed series.')


if __name__ == '__main__':
    main()
