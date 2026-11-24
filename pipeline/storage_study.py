"""Reproducible storage study; does not change distributed atlas data.

python -m pipeline.storage_study
Only standard-library dependencies. Byte counts exclude HTTP headers.
"""
import gzip
import hashlib
import json
import struct
from pathlib import Path
from pipeline.validate import require

ROOT = Path(__file__).resolve().parents[1]


def encoded(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


def sizes(raw):
    return {'raw_bytes': len(raw), 'gzip_bytes': len(gzip.compress(raw, mtime=0))}


def year_start_day(civil_year):
    """Proposed arithmetic coordinate: Jan 1, proleptic Gregorian, 1 CE = day 0.

    Negative civil years map to astronomical years internally. This is not a
    conversion of an original Julian/regnal/BP date or a claim of day precision.
    """
    if civil_year == 0:
        raise ValueError('Civil chronology has no year zero')
    astronomical = civil_year if civil_year > 0 else civil_year + 1
    previous = astronomical - 1
    return 365 * previous + previous // 4 - previous // 100 + previous // 400


def compact_ledger(data):
    """Intern cell references, retain every source field, separate stable geometry."""
    ids = [f['id'] for f in data['cells']['features']]
    lookup = {id: i for i, id in enumerate(ids)}
    rest = {k: v for k, v in data.items() if k not in ('cells', 'direct', 'inferred')}
    direct = [[lookup[r['cell']], r['attestation']] for r in data['direct']]
    inferred = [{**r, 'cells': [lookup[id] for id in r['cells']]} for r in data['inferred']]
    return {'metadata': rest, 'cell_ids': ids, 'direct': direct, 'inferred': inferred}


def restore_ledger(index, geometry):
    ids = index['cell_ids']
    return {**index['metadata'], 'cells': geometry,
            'direct': [{'cell': ids[i], 'attestation': a} for i, a in index['direct']],
            'inferred': [{**r, 'cells': [ids[i] for i in r['cells']]} for r in index['inferred']]}


def study(data, technologies, original_bytes):
    compact = compact_ledger(data)
    require(restore_ledger(compact, data['cells']) == data,'Compact ledger did not round-trip to the original data')
    by_id = {a['id']: a for a in technologies['attestations']}
    cell_numbers = {f['id']: i for i, f in enumerate(data['cells']['features'])}
    # Only compare timestamp encodings here: provenance stays in the claim table.
    rows = [(cell_numbers[r['cell']], by_id[r['attestation']]['date_from'],
             by_id[r['attestation']]['date_to'], i) for i, r in enumerate(data['direct'])]
    year_record, day_record = struct.Struct('<IiiI'), struct.Struct('<IqqI')
    annual = b''.join(year_record.pack(*r) for r in rows)
    # Year-only facts expand to enclosing year bounds; their precision remains year.
    daily = b''.join(day_record.pack(cell, year_start_day(lo),
                    year_start_day(hi + 1 if hi != -1 else 1), claim)
                    for cell, lo, hi, claim in rows)
    cells, packages, years = 100_000, 100, 10_000
    changes = 1_000_000
    return {
        'schema_version': 1,
        'inputs': {'regional_sha256': hashlib.sha256(original_bytes).hexdigest(),
                   'technology_sha256': hashlib.sha256(encoded(technologies)).hexdigest()},
        'counts': {'cells': len(data['cells']['features']), 'packages': len(technologies['packages']),
                   'attestations': len(technologies['attestations']), 'direct_rows': len(data['direct']),
                   'inference_groups': len(data['inferred']),
                   'inferred_cell_memberships': sum(len(r['cells']) for r in data['inferred'])},
        'current_ledger': sizes(original_bytes),
        'geometry_once': sizes(encoded(data['cells'])),
        'current_ledger_without_geometry': sizes(encoded({k: v for k, v in data.items() if k != 'cells'})),
        'reference_index_without_geometry': sizes(encoded(compact)),
        'index_round_trip_equal': True,
        'same_32_direct_rows': {
            'year_32bit_record_bytes': year_record.size, 'day_64bit_record_bytes': day_record.size,
            'annual_endpoints': sizes(annual), 'day_endpoints': sizes(daily),
            'excludes': 'Evidence/source dictionaries, grid geometry, spatial and temporal indexes. Day bounds do not change source precision.'},
        'illustrative_scale_not_a_forecast': {
            'cells': cells, 'technologies': packages, 'years': years,
            'one_byte_state_annual_bytes': cells * packages * years,
            'one_byte_state_monthly_bytes': cells * packages * years * 12,
            'one_byte_state_daily_bytes': cells * packages * years * 365,
            'bitset_state_daily_bytes': (cells * packages * years * 365 + 7) // 8,
            'sparse_change_rows': changes, 'sparse_fixed_record_bytes': 32,
            'sparse_changes_bytes': changes * 32,
            'sparse_excludes': 'Geometry, citations, claim metadata, membership sets, indexes, checkpoints and codec overhead.',
            'dense_assumption': '365-day illustrative year; one byte per cell/technology/time step. State only, no evidence/provenance.'},
        's2_candidate_counts': {str(level): 6 * 4 ** level for level in (6, 7, 8, 9)},
        'interpretation': 'Sparse storage scales with claims/changes and memberships, not the number of available playback instants. No H3/S2 or database codec benchmark was performed.'}


def main():
    raw = (ROOT / 'atlas/data/technology-regions.json').read_bytes()
    data = json.loads(raw)
    live=None
    if data.get('schema_version')==2:
        live={'schema_version':2,'manifest_bytes':len(raw),'cell_count':data['grid']['count'],
              'geometry_bytes':sum(p['bytes'] for p in data['grid']['partitions']),
              'metadata_bytes':data['grid']['index']['bytes'],
              'claims_bytes':sum(p['bytes'] for p in data['packages']),
              'shared_cell_sets_bytes':data['cell_sets']['bytes'],
              'claims':sum(p['claims'] for p in data['packages'])}
        raw=gzip.decompress((ROOT/'benchmarks/technology-regions-v1.json.gz').read_bytes());data=json.loads(raw)
    technologies = json.loads((ROOT / 'atlas/data/technologies.json').read_text(encoding='utf-8'))
    result = study(data, technologies, raw)
    if live:result['implemented_v2']=live
    if live:result['baseline_note']='The v1 experiment uses the archived pre-migration ledger. implemented_v2 reports current shipped partitions; the separate S2 pilot measures grid resolution.'
    out = ROOT / 'benchmarks/storage-study-2026-11-22.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
