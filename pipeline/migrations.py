"""Validate and package schematic migration models and separately dated site evidence."""
import json
import math
from pathlib import Path
from pipeline.age_systems import BP_EPOCH, KNOWN_SYSTEMS, is_calibrated
from pipeline.chronology import bp_to_civil
from pipeline.curated_schema import validate_sources
from pipeline.validate import require
ROOT=Path(__file__).resolve().parents[1]

def validate(data):
    ids=set()
    for r in data['records']:
        require(r['id'] not in ids,f"Duplicate record ID {r['id']}")
        ids.add(r['id'])
        require(r['kind'] in ['route','site'],f"{r['id']}: kind must be route or site")
        require(all(type(r[k]) is int and r[k]!=0 for k in ['date_from','date_to']),
                f"{r['id']}: civil-year bounds must be non-zero integers")
        require(-298051<=r['date_from']<=r['date_to']<=2026,f"{r['id']}: civil-year range out of bounds")
        require(len(r['coordinates']) >= (2 if r['kind']=='route' else 1),
                f"{r['id']}: a route needs at least two coordinates, a site at least one")
        for x,y in r['coordinates']:
            require(math.isfinite(x) and math.isfinite(y) and -180<=x<=180 and -85<=y<=85,
                    f"{r['id']}: coordinate outside the valid range")
        require(all(r[k] for k in ['name','date_label','summary','caveat']),f"{r['id']}: missing a required text field")
        require(r['sources'] and all(s in data['sources'] for s in r['sources']),
                f"{r['id']}: missing or unknown source citation")
        if 'source_age' in r:
            age=r['source_age']
            require(bool(age.get('system')),f"{r['id']}: source age must declare its age system")
            require(age['system'] in KNOWN_SYSTEMS,f"{r['id']}: unknown age system {age['system']!r}")
            require(age['epoch']==BP_EPOCH,
                    f"{r['id']}: source age must use the {BP_EPOCH} epoch as its plotting reference")
            require(age['oldest']>=age['youngest'],
                    f"{r['id']}: source age must use the 1950 BP epoch with oldest >= youngest")
            require(r['date_from']==bp_to_civil(age['oldest']) and r['date_to']==bp_to_civil(age['youngest']),
                    f"{r['id']}: civil years do not match the cited source age")
            if is_calibrated(age['system']):
                require(not age.get('approximate'),
                        f"{r['id']}: a calibrated {age['system']} age must not be marked approximate")
            else:
                require(age.get('approximate') is True,
                        f"{r['id']}: the {age['system']} age system is not calibrated, so the record must mark it approximate")
    validate_sources(data['sources'])
    return data

def enrich(data):
    """Return a copy that says whether each cited age is calibrated.

    The validator only knows that a claim is sound; the published record has to
    carry the distinction so nothing downstream reads an uncalibrated estimate
    as a date.
    """
    enriched=dict(data)
    records=[]
    for r in data['records']:
        record=dict(r)
        age=record.get('source_age')
        if age is not None:record['age_calibrated']=is_calibrated(age['system'])
        records.append(record)
    enriched['records']=records
    return enriched

def main():
    data=enrich(validate(json.loads((ROOT/'pipeline/curated/migrations.json').read_text(encoding='utf-8'))))
    (ROOT/'atlas/data/migrations.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(f"Packaged {len(data['records'])} migration/site stories")

if __name__=='__main__': main()
