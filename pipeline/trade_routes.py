"""Validate an original, cited catalogue of historical network phases."""
import json,math
from pathlib import Path
from pipeline.temporal import day_number,year_bounds
ROOT=Path(__file__).resolve().parents[1]

def validate(data):
    ids=set()
    for r in data['routes']:
        assert r['id'] not in ids;ids.add(r['id'])
        assert r['kind'] in ['land','sea','canal']
        assert r['from']!=0 and r['to']!=0 and r['from']<r['to']
        assert r['period_note'] and r['summary'] and r['date_label'] and r['goods']
        assert r['sources'] and all(s in data['sources'] for s in r['sources'])
        for segment in r['segments']:
            assert segment['name'] and segment['places'] and len(segment['coordinates'])>=2
            for lon,lat in segment['coordinates']:
                assert math.isfinite(lon) and math.isfinite(lat) and -180<=lon<=180 and -90<=lat<=90
        start=day_number(r['from'])
        if r.get('start_date'):
            y,m,d=map(int,r['start_date'].split('-'));assert y==r['from'];start=day_number(y,m,d)
        r['time']={'from_day':start,'to_day':day_number(r['to']),
                   'precision':'day opening; year envelope' if r.get('start_date') else 'broad year envelope'}
        for c in r.get('closures',[]):
            assert r['from']<=c['from']<c['to']<=r['to'] and c['note']
    for s in data['sources'].values():assert s['url'].startswith('https:') and s['author'] and s['locator']
    return data

def load_curated():return validate(json.loads((ROOT/'pipeline/curated/trade-routes.json').read_text(encoding='utf-8')))

def main():
    data=load_curated();(ROOT/'atlas/data/trade-routes.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(f'Packaged {len(data["routes"])} sourced trade-network phases; schematic geography, explicit time envelopes.')
if __name__=='__main__':main()
