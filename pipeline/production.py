"""Build compact, country-indexed activity snapshots from reviewed observations.

The normalized input retains values, units, citations and raw checksums. The
viewer ships positive-presence categories, not annual world snapshots or farm
locations. Country geometry is shared and stays in the offline build inputs.
"""
import json
import math
from collections import defaultdict
from pathlib import Path

from pipeline.validate import require

ROOT = Path(__file__).resolve().parents[1]
CURATED = ROOT/'pipeline/curated'


def observations(snapshot):
    """Expand dictionary-encoded series only in memory, preserving missing years."""
    for series in snapshot['series']:
        for code, values in series['values'].items():
            for year, value in values:
                yield {'country': code, 'package': series['package'], 'capability': series['capability'],
                       'year': year, 'value': value, 'unit': series['unit'], 'source': series['source']}


def build(snapshot, scopes, definitions):
    grouped = defaultdict(list)
    skipped = []
    seen = set()
    for row in observations(snapshot):
        require(row['source'] in snapshot['sources'], 'Unknown production source')
        require(type(row['year']) is int and 1900 <= row['year'] <= 2026, 'Invalid statistical year')
        require(type(row['value']) in (int, float) and math.isfinite(row['value']) and row['value'] >= 0, 'Invalid production/stock value')
        require(row['unit'] in ('tonnes', 'animals', 'million tonnes'), 'Unknown statistical unit')
        key = row['country'], row['package'], row['capability'], row['year']
        require(key not in seen, 'Duplicate production/stock observation')
        seen.add(key)
        if row['value'] == 0:
            continue
        if row['country'] not in scopes:
            skipped.append([row['country'], row['capability'], row['year']])
            continue
        grouped[row['country'], row['package'], row['year']].append(row)
    coverage = []
    phases = []
    for code, package in sorted({(c, p) for c, p, y in grouped}):
        years = sorted(y for c, p, y in grouped if c == code and p == package)
        current = None
        for year in years:
            rows = grouped[code, package, year]
            signature = tuple(sorted((r['capability'], r['source']) for r in rows))
            if current and year == current[1]+1 and signature == current[2]:
                current[1] = year
            else:
                if current: phases.append((code, package, *current))
                current = [year, year, signature]
        if current: phases.append((code, package, *current))
    for code, package, first, last, signature in phases:
        defs = {d['id']: d for d in definitions[package]}
        caps = {cap for cap, source in signature}
        require(caps <= defs.keys(), 'Unknown statistical capability')
        species = sorted(caps)
        for cap in list(caps):
            while defs[cap].get('parent'):
                cap = defs[cap]['parent']
                caps.add(cap)
        name = scopes[code]['name']
        sources = sorted({source for cap, source in signature})
        span = str(first) if first == last else f'{first}–{last}'
        coverage.append({
            'id': f'production-{package}-{code.lower()}-{first}-{last}', 'package': package,
            'name': f'{name} - annual reports {span}', 'basis': 'regional evidence',
            'from_year': first, 'through_year': 2026,
            'date_label': f'{span} reporting years; not arrival dates',
            'components': [defs[c]['name'] for c in species],
            'capabilities': sorted(caps), 'meaning': 'National presence, not a farm or factory map.',
            'summary': 'Positive production or live-animal stocks reported.',
            'assumption': 'Modern country geometry indexes the reporting unit, not historical borders or uniform land use. First reported year is not first adoption.',
            'scope': {'kind': 'modern-country', 'code': code},
            'sources': sources+['production-country-index'],
            'activity': {'from_year': first, 'through_year': last, 'kind': 'snapshot',
                         'note': 'Positive annual reports in every year of this span; no daily operation or later continuation inferred.', 'sources': sources}})
    return {'sources': snapshot['sources'], 'coverage': coverage}, skipped


def main():
    snapshot = json.loads((CURATED/'production-observations.json').read_text(encoding='utf-8'))
    scopes = json.loads((CURATED/'production-country-scopes.json').read_text(encoding='utf-8'))['countries']
    defs = json.loads((CURATED/'technology-capabilities.json').read_text(encoding='utf-8'))['definitions']
    result, skipped = build(snapshot, scopes, defs)
    (CURATED/'production-snapshot.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    report = {'observations': sum(1 for _ in observations(snapshot)), 'coverage_records': len(result['coverage']),
              'unmapped_positive_observations': skipped,
              'meaning': 'Selected positive reporting-unit observations; unmatched countries/territories remain explicit gaps. No zeros or missing values imply permanent loss.'}
    (ROOT/'pipeline/production-report.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(f'Built {len(result["coverage"])} sparse country activity phases; {len(skipped)} positive observations lack a scope.')


if __name__ == '__main__':
    main()
