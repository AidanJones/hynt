"""Validate an original, cited catalogue of historical network phases."""
import json,math
from pathlib import Path
from pipeline.temporal import day_number,parse_iso_date,year_bounds
from pipeline.validate import require
ROOT=Path(__file__).resolve().parents[1]

def validate(data):
    ids=set()
    for r in data['routes']:
        require(r['id'] not in ids,f"Duplicate route ID {r['id']}")
        ids.add(r['id'])
        require(r['kind'] in ['land','sea','canal'],f"{r['id']}: kind must be land, sea or canal")
        require(r['from']!=0 and r['to']!=0 and r['from']<r['to'],
                f"{r['id']}: civil-year bounds must be non-zero and increasing")
        require(r['period_note'] and r['summary'] and r['date_label'] and r['goods'],
                f"{r['id']}: missing a required text field")
        require(r['sources'] and all(s in data['sources'] for s in r['sources']),
                f"{r['id']}: missing or unknown source citation")
        for segment in r['segments']:
            require(segment['name'] and segment['places'] and len(segment['coordinates'])>=2,
                    f"{r['id']}: segment needs a name, places and at least two coordinates")
            for lon,lat in segment['coordinates']:
                require(math.isfinite(lon) and math.isfinite(lat) and -180<=lon<=180 and -90<=lat<=90,
                        f"{r['id']}: coordinate outside the valid range")
        start=day_number(r['from'])
        if r.get('start_date'):
            y,m,d=parse_iso_date(r['start_date'])
            require(y==r['from'],f"{r['id']}: start_date year does not match the route start year")
            start=day_number(y,m,d)
        r['time']={'from_day':start,'to_day':day_number(r['to']),
                   'precision':'day opening; year envelope' if r.get('start_date') else 'broad year envelope'}
        for c in r.get('closures',[]):
            require(r['from']<=c['from']<c['to']<=r['to'] and c['note'],
                    f"{r['id']}: closure must fall inside the route window and carry a note")
    for sid,s in data['sources'].items():
        require(s['url'].startswith('https://') and s['author'] and s['locator'],
                f'{sid}: source needs an https URL, author and locator')
    return data

def load_curated():return validate(json.loads((ROOT/'pipeline/curated/trade-routes.json').read_text(encoding='utf-8')))

def main():
    data=load_curated();(ROOT/'atlas/data/trade-routes.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(f'Packaged {len(data["routes"])} sourced trade-network phases; schematic geography, explicit time envelopes.')
if __name__=='__main__':main()
