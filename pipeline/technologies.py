"""Validate and package original curated technology evidence, without fetching sources."""
import json
import gzip
import hashlib
import math
from functools import lru_cache
from pathlib import Path
from pipeline.chronology import bp_to_civil, civil_ordinal
from pipeline.temporal import occurrence,year_bounds
from pipeline.validate import require
from pipeline.activity import activity_window

ROOT = Path(__file__).resolve().parents[1]


def validate_calibration_comparisons(dating, source_ids, aid):
    comparisons = dating.get('comparisons', [])
    require(isinstance(comparisons, list) and ('comparisons' not in dating or comparisons),
            f'{aid}: calibration comparisons must be a nonempty list')
    identifiers = set()
    for result in comparisons:
        fields = {'id', 'label', 'method', 'curve', 'curve_source', 'curve_sha256', 'code_sha256',
                  'grid_step_years', 'requested_probability', 'achieved_probability', 'ranges', 'note',
                  'input_age_bp', 'input_sd'}
        require(isinstance(result, dict) and result.keys() == fields, f'{aid}: unsupported calibration comparison')
        require(all(isinstance(result[k], str) and result[k].strip() for k in ('id', 'label', 'note')),
                f'{aid}: missing calibration description')
        require(result['id'] and result['id'] not in identifiers, f'{aid}: duplicate calibration comparison')
        identifiers.add(result['id'])
        require(result['curve'] == 'IntCal20' and result['method'] == 'normal-age-annual-hpd-v1'
                and type(result['grid_step_years']) is int and result['grid_step_years'] == 1,
                f'{aid}: unsupported calibration method or grid')
        require(result['curve_source'] in source_ids and result['label'] and result['note'],
                f'{aid}: calibration comparison lacks a source or explanation')
        require(all(type(result[key]) in (int, float) and result[key] == dating[parent]
                    for key, parent in [('input_age_bp', 'uncalibrated_bp'), ('input_sd', 'uncalibrated_sd')]),
                f'{aid}: calibration comparison has stale measurement inputs')
        for key in ('curve_sha256', 'code_sha256'):
            value = result[key]
            require(isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value),
                    f'{aid}: invalid calibration provenance hash')
        for key in ('requested_probability', 'achieved_probability'):
            value = result[key]
            require(type(value) in (int, float) and math.isfinite(value) and 0 < value <= 1,
                    f'{aid}: invalid calibration probability')
        require(result['requested_probability'] < 1 and
                result['achieved_probability'] >= result['requested_probability'], f'{aid}: insufficient retained probability')
        require(isinstance(result['ranges'], list) and result['ranges'], f'{aid}: missing calibrated ranges')
        previous, mass = None, 0
        for interval in result['ranges']:
            require(isinstance(interval, dict) and interval.keys() == {'from_year', 'to_year', 'probability'},
                    f'{aid}: invalid calibration interval fields')
            lo, hi, probability = interval['from_year'], interval['to_year'], interval['probability']
            require(type(lo) is int and type(hi) is int and lo != 0 and hi != 0 and -100000 <= lo <= hi <= 2026,
                    f'{aid}: invalid calibration civil years')
            require(previous is None or civil_ordinal(lo) > civil_ordinal(previous)+1,
                    f'{aid}: calibration ranges overlap, are unordered or should be merged')
            require(type(probability) in (int, float) and math.isfinite(probability) and 0 < probability <= 1,
                    f'{aid}: invalid interval probability')
            previous = hi
            mass += probability
        require(math.isclose(mass, result['achieved_probability'], abs_tol=1e-9, rel_tol=0),
                f'{aid}: interval masses disagree with retained probability')

def load_curated():
    data = json.loads((ROOT / 'pipeline/curated/technologies.json').read_text(encoding='utf-8'))
    for filename in ['technology-expansion.json', 'technology-regional.json', 'technology-americas.json', 'technology-expansion-2026.json', 'technology-research-2026.json', 'technology-dispersal.json']:
        extension = json.loads((ROOT / 'pipeline/curated' / filename).read_text(encoding='utf-8'))
        for key in ['packages','attestations','transmissions']:
            data[key].extend(extension[key])
        require(not data['sources'].keys() & extension['sources'].keys(),
                f'Duplicate source IDs between technologies.json and {filename}')
        data['sources'].update(extension['sources'])
    context = json.loads((ROOT / 'pipeline/curated/technology-context.json').read_text(encoding='utf-8'))
    require(not data['sources'].keys() & context['sources'].keys(), 'Duplicate technology context source IDs')
    data['sources'].update(context['sources'])
    data['objects'] = context['objects']
    data['evidence_reviews'] = context['evidence_reviews']
    extension = json.loads((ROOT / 'pipeline/curated/technology-coverage.json').read_text(encoding='utf-8'))
    require(not data['sources'].keys() & extension['sources'].keys(),
            'Duplicate source IDs between technologies.json and technology-coverage.json')
    data['sources'].update(extension['sources'])
    data['coverage'] = extension['coverage']
    capability = json.loads((ROOT / 'pipeline/curated/technology-capabilities.json').read_text(encoding='utf-8'))
    data['capability_definitions'] = capability['definitions']
    for key in ('attestations', 'coverage'):
        for record in data[key]:
            require(record['id'] in capability[key], f"Missing explicit capabilities for {record['id']}")
            record['capabilities'] = capability[key][record['id']]
    production=json.loads((ROOT/'pipeline/curated/production-snapshot.json').read_text(encoding='utf-8'))
    require(not data['sources'].keys() & production['sources'].keys(), 'Duplicate production source IDs')
    data['sources'].update(production['sources'])
    data['coverage'].extend(production['coverage'])
    data['spread_reference_cases']=json.loads((ROOT/'pipeline/curated/spread-reference-cases.json').read_text(encoding='utf-8'))['cases']
    return data


def validate(data):
    """Check the curated evidence without changing it.

    The derived temporal envelope is computed here because a transmission is
    only sound if its endpoints line up, but it is attached to the records by
    `enrich`, so that what was checked and what was derived stay apart.
    """
    packages = {p['id']: p for p in data['packages']}
    for case in data.get('spread_reference_cases',[]):
        require(case['technology'] in packages and case['use']=='comparison-only','Research speed cases must not become universal runtime rules')
        for comparison in case['comparisons']:
            require(0<comparison['min_km_per_year']<=comparison['max_km_per_year'],'Invalid research comparison range')
    require(len(packages) == len(data['packages']), 'Duplicate package IDs')
    records = {a['id']: a for a in data['attestations']}
    for key in ('attestations', 'coverage'):
        for record in data.get(key, []):
            declared = {c['id'] for c in data.get('capability_definitions', {}).get(record['package'], [])}
            if declared:
                require(record.get('capabilities') and set(record['capabilities']) <= declared, f"Invalid capabilities for {record['id']}")
                for definition in data['capability_definitions'][record['package']]:
                    if definition['id'] in record['capabilities'] and definition.get('parent'):
                        require(definition['parent'] in record['capabilities'],f"Missing parent capability for {record['id']}")
    require(len(records) == len(data['attestations']), 'Duplicate evidence IDs')
    objects = {o['id']:o for o in data.get('objects', [])}
    require(len(objects) == len(data.get('objects', [])), 'Duplicate shared object IDs')
    for record in [*records.values(), *data.get('coverage', [])]:
        if 'activity' in record:
            activity_window(record['activity'], data['sources'])
    for record in records.values():
        if record.get('object_id'):
            require(record['object_id'] in objects, f"{record['id']}: unknown shared object")
    for oid, obj in objects.items():
        members = [r for r in records.values() if r.get('object_id') == oid]
        require(len(members) >= 2 and len({r['package'] for r in members}) == len(members),
                f'{oid}: shared object needs distinct package observations')
        require(len({(occurrence(r)['earliest'],occurrence(r)['latest_exclusive']) for r in members}) == 1,
                f'{oid}: shared object observations disagree about the object date')
        require(obj['name'] and obj['summary'] and obj['sources'] and all(s in data['sources'] for s in obj['sources']),
                f'{oid}: invalid object source or description')
        require(all(set(r['sources']) & set(obj['sources']) for r in members), f'{oid}: members lack a shared source')
    review_ids = set()
    for review in data.get('evidence_reviews', []):
        rid = review['id']
        require(rid not in review_ids and rid not in records, f'{rid}: duplicate review ID')
        review_ids.add(rid)
        require(review['package'] in packages and review['status'] == 'research-only', f'{rid}: invalid research scope')
        require(not {'coordinates','capabilities','date_from','date_to'} & review.keys(), f'{rid}: research-only context cannot be mapped evidence')
        require(review['title'] and review['context'] and review['conclusion'] and review['findings'] and review['sources']
                and all(s in data['sources'] for s in review['sources']), f'{rid}: missing review source or text')
        for finding in review['findings']:
            require(finding['role'] in ('material','superseded-material','modelled-material-phase','textual-assessment'),
                    f'{rid}: unsupported date role')
            require(all(type(finding[k]) is int and finding[k] != 0 for k in ('from_year','to_year'))
                    and -10000 <= finding['from_year'] <= finding['to_year'] <= 2026, f'{rid}: invalid review date range')
            require(finding['label'] and finding['source'] in review['sources'], f'{rid}: invalid finding source')
    temporal = {}
    for p in packages.values():
        require(p['name'] and p['components'] and p['description'], f"{p['id']}: package needs a name, components and description")
    for a in records.values():
        aid = a['id']
        require(a['package'] in packages, f"{aid}: package {a['package']} is not declared")
        require(all(type(a[k]) is int and a[k] != 0 for k in ['date_from', 'date_to']),
                f"{aid}: civil-year bounds must be non-zero integers")
        require(-10000 <= a['date_from'] <= a['date_to'] <= 2026, f"{aid}: civil-year range out of bounds")
        require(len(a['coordinates']) == 2 and all(math.isfinite(v) for v in a['coordinates']),
                f"{aid}: needs a finite coordinate pair")
        require(-180 <= a['coordinates'][0] <= 180 and -90 <= a['coordinates'][1] <= 90,
                f"{aid}: coordinate outside the valid range")
        require(a['location_note'] and a['summary'] and a['evidence'] and a['date_label'],
                f"{aid}: missing a required text field")
        require(a['sources'] and all(s in data['sources'] for s in a['sources']),
                f"{aid}: missing or unknown source citation")
        temporal[aid] = occurrence(a)
        if 'dating' in a:
            dating = a['dating']
            fields = {'method', 'sample', 'lab_id', 'material', 'uncalibrated_bp', 'uncalibrated_sd',
                      'calibrated_from_year', 'calibrated_to_year', 'interval_label', 'calibration_note', 'source'}
            require(isinstance(dating, dict) and fields <= dating.keys() and dating.keys() <= fields | {'comparisons'},
                    f'{aid}: incomplete or unsupported dating provenance')
            require(dating['method'] == 'AMS radiocarbon' and dating['source'] in a['sources'],
                    f'{aid}: invalid dating method or source')
            require(all(isinstance(dating[k], str) and dating[k].strip()
                        for k in ('sample', 'lab_id', 'material', 'interval_label', 'calibration_note')),
                    f'{aid}: missing sample or calibration description')
            require(all(type(dating[k]) in (int, float) and math.isfinite(dating[k]) and dating[k] > 0
                        for k in ('uncalibrated_bp', 'uncalibrated_sd')), f'{aid}: invalid raw radiocarbon measurement')
            require(all(type(dating[k]) is int for k in ('calibrated_from_year', 'calibrated_to_year'))
                    and (dating['calibrated_from_year'], dating['calibrated_to_year']) == (a['date_from'], a['date_to']),
                    f'{aid}: map bounds must match the reported calibrated interval')
            require((temporal[aid]['earliest'], temporal[aid]['latest_exclusive']) ==
                    (year_bounds(a['date_from'])[0], year_bounds(a['date_to'])[1]),
                    f'{aid}: selecting a day cannot sharpen a calibrated interval')
            validate_calibration_comparisons(dating, a['sources'], aid)
        if 'source_date' in a:
            date = a['source_date']
            require(date['system'] == 'cal BP', f"{aid}: source_date must use the calibrated BP system")
            require(a['date_from'] == bp_to_civil(date['oldest']), f"{aid}: date_from does not match the cited BP age")
            require(a['date_to'] == bp_to_civil(date['youngest']), f"{aid}: date_to does not match the cited BP age")
    coverage_ids = set()
    for c in data.get('coverage', []):
        if c.get('seed'):
            seed = records.get(c['seed'])
            require(seed is not None and seed['package'] == c['package'], f"{c['id']}: invalid seed")
            require(c['from_year'] >= seed['date_to'], f"{c['id']}: coverage predates seed")
            require(set(c.get('capabilities', [])) <= set(seed.get('capabilities', [])), f"{c['id']}: coverage broadens seed capabilities")
        require(c['id'] not in coverage_ids, f"Duplicate coverage ID {c['id']}")
        coverage_ids.add(c['id'])
        require(c['package'] in packages and c['basis'] in ('regional assumption', 'regional evidence'),
                f"{c['id']}: unknown package or coverage basis")
        require(all(type(c[k]) is int and c[k] != 0 for k in ('from_year', 'through_year')),
                f"{c['id']}: coverage years must be non-zero integers")
        require(-10000 <= c['from_year'] <= c['through_year'] <= 2026, f"{c['id']}: coverage years out of bounds")
        require(c['scope']['kind'] in ('world-land', 'geometry', 'modern-country'), f"{c['id']}: unknown coverage scope")
        if c['scope']['kind'] == 'geometry':
            from shapely.geometry import shape
            area = shape(c['scope']['geometry'])
            require(area.geom_type in ('Polygon', 'MultiPolygon') and area.is_valid and not area.is_empty,
                    f"{c['id']}: coverage geometry must be a valid, non-empty polygon")
        if c['scope']['kind'] == 'modern-country':
            require(c['scope']['code'] in country_scopes(), f"{c['id']}: unknown country scope")
        require(c['name'] and c['components'] and c['meaning'] and c['summary'] and c['assumption'] and c['date_label'],
                f"{c['id']}: missing a required text field")
        require(c['sources'] and all(s in data['sources'] for s in c['sources']),
                f"{c['id']}: missing or unknown source citation")
        if c.get('start_parts'):
            occurrence({'date_from':c['from_year'],'date_to':c['from_year'],'date_parts':c['start_parts']})
    seen = set()
    for edge in data['transmissions']:
        require(edge['id'] not in seen, f"Duplicate transmission ID {edge['id']}")
        seen.add(edge['id'])
        origin, target = records[edge['origin']], records[edge['destination']]
        require(origin['package'] == target['package'] == edge['package'],
                f"{edge['id']}: transmission endpoints must share the declared package")
        require(origin['date_to'] <= target['date_from'], 'Transmission predates its origin')
        require(temporal[origin['id']]['latest_exclusive']-1 <= temporal[target['id']]['earliest'],
                'Transmission chronology is not supported at source precision')
        require(edge['sources'] and all(s in data['sources'] for s in edge['sources']),
                f"{edge['id']}: missing or unknown source citation")
        require(edge['summary'] and edge['kind'], f"{edge['id']}: missing summary or kind")
    for sid, source in data['sources'].items():
        require(source['url'].startswith('https://') and source['author'] and source['locator'],
                f'{sid}: source needs an https URL, author and locator')
    return data


def enrich(data):
    """Return the evidence with the temporal envelope derived from it.

    The published records carry the envelope the validator worked from, so a
    reader can see the same chronology the checks were made against.
    """
    enriched = dict(data)
    enriched['schema_version'] = 2
    enriched['attestations'] = [dict(a, temporal=occurrence(a), **({'activity':activity_window(a['activity'],data['sources'])} if a.get('activity') else {})) for a in data['attestations']]
    records={a['id']:a for a in data['attestations']}
    enriched['coverage'] = [dict(c,scope=published_scope(c['scope']),effective_from=coverage_start(c,records), **({'activity':activity_window(c['activity'],data['sources'])} if c.get('activity') else {})) for c in data.get('coverage',[])]
    return enriched


def published_scope(scope):
    """Retain authoritative polygons with compact bounds and a provenance hash."""
    if scope['kind'] != 'geometry':
        return scope
    from shapely.geometry import shape
    raw=json.dumps(scope['geometry'],sort_keys=True,separators=(',',':')).encode()
    return {**scope,'bounds':list(shape(scope['geometry']).bounds),
            'geometry_sha256':hashlib.sha256(raw).hexdigest()}


@lru_cache(maxsize=1)
def country_scopes():
    return json.loads((ROOT/'pipeline/curated/production-country-scopes.json').read_text(encoding='utf-8'))['countries']


def coverage_start(record,attestations):
    start=year_bounds(record['from_year'])[0]
    if record.get('start_parts'):
        start=occurrence({'date_from':record['from_year'],'date_to':record['from_year'],'date_parts':record['start_parts']})['latest_exclusive']-1
    if record.get('seed'):
        start=max(start,occurrence(attestations[record['seed']])['latest_exclusive']-1)
    return start


def read_published(path=None):
    path=path or ROOT/'atlas/data/technologies.json'
    data=json.loads(path.read_text(encoding='utf-8'))
    for key in ('regional_snapshot','production_snapshot'):
        if not data.get(key):continue
        ref=data.pop(key)
        raw=(path.parent/ref['url'].removeprefix('data/')).read_bytes()
        require(len(raw)==ref['bytes'] and hashlib.sha256(raw).hexdigest()==ref['sha256'], 'Coverage snapshot checksum mismatch')
        coverage=json.loads(gzip.decompress(raw))['coverage']
        require(len(coverage)==ref['records'], 'Coverage snapshot count mismatch')
        data['coverage'].extend(coverage)
    require(len({c['id'] for c in data['coverage']})==len(data['coverage']), 'Duplicate hydrated coverage')
    return data


def main():
    from pipeline.production import main as build_production
    build_production()
    from pipeline.package import deterministic_gzip
    data = enrich(validate(load_curated()))
    production_ids={c['id'] for c in json.loads((ROOT/'pipeline/curated/production-snapshot.json').read_text(encoding='utf-8'))['coverage']}
    rows=[c for c in data['coverage'] if c['id'] in production_ids]
    data['coverage']=[c for c in data['coverage'] if c['id'] not in production_ids]
    packed=deterministic_gzip(json.dumps({'coverage':rows},ensure_ascii=False,separators=(',',':')).encode())
    (ROOT/'atlas/data/production-snapshot.json.gz').write_bytes(packed)
    data['production_snapshot']={'url':'data/production-snapshot.json.gz','bytes':len(packed),'sha256':hashlib.sha256(packed).hexdigest(),'records':len(rows)}
    regional=deterministic_gzip(json.dumps({'coverage':data['coverage']},ensure_ascii=False,separators=(',',':')).encode())
    (ROOT/'atlas/data/regional-coverage.json.gz').write_bytes(regional)
    data['regional_snapshot']={'url':'data/regional-coverage.json.gz','bytes':len(regional),'sha256':hashlib.sha256(regional).hexdigest(),'records':len(data['coverage'])}
    data['coverage']=[]
    (ROOT / 'atlas/data/technologies.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f"Packaged {len(data['packages'])} technology packages, {len(data['attestations'])} attestations, {len(data['transmissions'])} evidenced links")


if __name__ == '__main__':
    main()
