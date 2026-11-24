"""Validate and package the small Britain/Wales evidence compilation."""
import json
import math
from pathlib import Path

from pipeline.validate import require

ROOT = Path(__file__).resolve().parents[1]


def validate(data):
    records = {r['id']: r for r in data['records']}
    require(len(records) == len(data['records']), 'Duplicate evidence IDs')
    for record in records.values():
        rid = record['id']
        require(record['kind'] in ('ruler', 'site', 'community', 'artefact'), f'{rid}: unknown evidence kind')
        require(all(type(record[k]) is int and record[k] != 0 for k in ['date_from', 'date_to']),
                f'{rid}: civil-year bounds must be non-zero integers')
        require(-10000 <= record['date_from'] <= record['date_to'] <= 2026, f'{rid}: civil-year range out of bounds')
        x, y = record['coordinates']
        require(all(math.isfinite(v) for v in [x, y]) and -9 <= x <= 3 and 49 <= y <= 61,
                f'{rid}: coordinates outside the Britain/Wales window')
        require(all(record[k] for k in ['date_basis', 'date_label', 'evidence', 'summary', 'location_note', 'name', 'place']),
                f'{rid}: missing a required text field')
        require(record['sources'] and all(s in data['sources'] for s in record['sources']),
                f'{rid}: missing or unknown source citation')
        require(all(other in records and other != record['id'] for other in record['related']),
                f'{rid}: related record is missing or self-referential')
    for sid, source in data['sources'].items():
        require(source['url'].startswith('https://') and source['locator'] and source['author'],
                f'{sid}: source needs an https URL, author and locator')
    return data


def main():
    data = validate(json.loads((ROOT / 'pipeline/curated/britain.json').read_text(encoding='utf-8')))
    (ROOT / 'atlas/data/britain.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f"Packaged {len(data['records'])} Britain/Wales evidence records")


if __name__ == '__main__':
    main()
