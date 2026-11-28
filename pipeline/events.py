"""Validate sourced events, typed relations and independently dated waypoints."""
import json
from pathlib import Path
from pipeline.temporal import occurrence,parse_iso_date
from pipeline.validate import require

ROOT=Path(__file__).resolve().parents[1]


def validate(data):
    """Check the curated evidence without changing it.

    The temporal envelope is derived here so a campaign's waypoints can be
    checked against each other, but it is attached to the records by
    `enrich`, so that what was checked and what was derived stay apart.
    """
    ids=set()
    def common(r):
        require(r['id'] not in ids,f"Duplicate record ID {r['id']}")
        ids.add(r['id'])
        require(type(r['year']) is int and r['year']!=0 and -3400<=r['year']<=2026,
                f"{r['id']}: event year must be a non-zero integer within -3400..2026")
        require(r['summary'] and r['sources'] and all(s in data['sources'] for s in r['sources']),
                f"{r['id']}: missing summary or unknown source citation")
    def coordinates(p):
        require(len(p)==2 and all(isinstance(v,(int,float)) for v in p), 'Coordinate must be a pair of numbers')
        require(-180<=p[0]<=180 and -90<=p[1]<=90, 'Coordinate outside the valid range')
    for e in data['events']:
        common(e);coordinates(e['coordinates'])
        require(e['category'] in ['battle','landing','political','founding','religious','technology','catastrophe'],
                f"{e['id']}: unknown event category")
        require(1<=e['importance']<=3,f"{e['id']}: importance must be 1..3")
        if 'date' in e:
            require(parse_iso_date(e['date'])[0]==e['year'],f"{e['id']}: date year does not match the event year")
    for c in data['campaigns']:
        common(c)
        require(c['attacker'] and c['defender'] and c['outcome'],f"{c['id']}: campaign needs attacker, defender and outcome")
        require(len(c['waypoints'])>=2,f"{c['id']}: campaign needs at least two dated waypoints")
        dates=[]
        for w in c['waypoints']:
            coordinates(w['coordinates'])
            require(parse_iso_date(w['date'])[0]==c['year'],
                    f"{c['id']}: waypoint {w['date']} is not in the campaign year")
            dates.append(occurrence({'year':c['year'],'date':w['date'],'calendar':c.get('calendar','gregorian')})['earliest'])
        require(all(a<b for a,b in zip(dates,dates[1:],strict=False)),f"{c['id']}: campaign waypoints must strictly increase in date")
    for r in data['relations']:
        common(r)
        require(r['origin'] and r['destination'] and r['kind'],f"{r['id']}: relation needs origin, destination and kind")
        require(len(r['coordinates'])==2,f"{r['id']}: relation needs two coordinate pairs")
        for p in r['coordinates']:coordinates(p)
    for sid,s in data['sources'].items():
        require(s['url'].startswith('https://') and s['author'] and s['locator'],
                f'{sid}: source needs an https URL, author and locator')
    return data


def enrich(data):
    """Return the evidence with the temporal envelope derived from it."""
    enriched=dict(data)
    enriched['schema_version']=2
    enriched['events']=[dict(e,temporal=occurrence(e)) for e in data['events']]
    campaigns=[]
    for c in data['campaigns']:
        campaign=dict(c)
        campaign['waypoints']=[dict(w,temporal=occurrence({'year':c['year'],'date':w['date'],'calendar':c.get('calendar','gregorian')})) for w in c['waypoints']]
        campaigns.append(campaign)
    enriched['campaigns']=campaigns
    enriched['relations']=[dict(r,temporal=occurrence(r)) for r in data['relations']]
    return enriched


def main():
    data=enrich(validate(json.loads((ROOT/'pipeline/curated/events.json').read_text(encoding='utf-8'))))
    (ROOT/'atlas/data/events.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(f'Packaged {len(data["events"])} events, {len(data["campaigns"])} campaigns and {len(data["relations"])} explicit relations.')


if __name__=='__main__':main()
