"""Validate and package original curated technology evidence, without fetching sources."""
import json
import math
from pathlib import Path
from pipeline.chronology import bp_to_civil
from pipeline.temporal import occurrence,year_bounds
from pipeline.validate import require

ROOT = Path(__file__).resolve().parents[1]

def load_curated():
    data = json.loads((ROOT / 'pipeline/curated/technologies.json').read_text(encoding='utf-8'))
    for filename in ['technology-expansion.json', 'technology-regional.json', 'technology-americas.json', 'technology-expansion-2026.json', 'technology-research-2026.json']:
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
        require(c['scope']['kind'] in ('world-land', 'geometry'), f"{c['id']}: unknown coverage scope")
        if c['scope']['kind'] == 'geometry':
            from shapely.geometry import shape
            area = shape(c['scope']['geometry'])
            require(area.geom_type in ('Polygon', 'MultiPolygon') and area.is_valid and not area.is_empty,
                    f"{c['id']}: coverage geometry must be a valid, non-empty polygon")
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
    enriched['attestations'] = [dict(a, temporal=occurrence(a)) for a in data['attestations']]
    records={a['id']:a for a in data['attestations']}
    enriched['coverage'] = [dict(c,effective_from=coverage_start(c,records)) for c in data.get('coverage',[])]
    return enriched


def coverage_start(record,attestations):
    start=year_bounds(record['from_year'])[0]
    if record.get('start_parts'):
        start=occurrence({'date_from':record['from_year'],'date_to':record['from_year'],'date_parts':record['start_parts']})['latest_exclusive']-1
    if record.get('seed'):
        start=max(start,occurrence(attestations[record['seed']])['latest_exclusive']-1)
    return start


def main():
    data = enrich(validate(load_curated()))
    (ROOT / 'atlas/data/technologies.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f"Packaged {len(data['packages'])} technology packages, {len(data['attestations'])} attestations, {len(data['transmissions'])} evidenced links")


if __name__ == '__main__':
    main()
