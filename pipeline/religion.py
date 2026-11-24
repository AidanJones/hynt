"""Keep state affiliation and population-majority observations separate."""
import json
from pathlib import Path
from pipeline.validate import require
ROOT=Path(__file__).resolve().parents[1]
def validate(data):
    ids=set()
    for r in data['records']:
        require(r['id'] not in ids,f"Duplicate record ID {r['id']}")
        ids.add(r['id'])
        require(r['kind'] in ['official','majority'] and r['entity'].startswith('Q'),
                f"{r['id']}: kind must be official/majority and entity must be a Wikidata QID")
        require(all(type(r[k]) is int and r[k]!=0 for k in ['from','to']) and r['from']<r['to'],
                f"{r['id']}: civil-year bounds must be non-zero integers and increasing")
        require(r['summary'] and r['religion'] and r['sources'] and all(s in data['sources'] for s in r['sources']),
                f"{r['id']}: missing summary, religion or unknown source citation")
        if r['kind']=='majority':
            require(50<r['share_percent']<=100,f"{r['id']}: a majority share must be above 50%")
    for sid,s in data['sources'].items():
        require(s['url'].startswith('https://') and s['author'] and s['locator'],
                f'{sid}: source needs an https URL, author and locator')
    return data
def main():
    data=validate(json.loads((ROOT/'pipeline/curated/religion.json').read_text(encoding='utf-8')))
    entities={e['id'] for e in json.loads((ROOT/'atlas/data/entities.json').read_text(encoding='utf-8'))}
    require(all(r['entity'] in entities for r in data['records']),
            'Religion observations reference an entity that is not in the entity index')
    (ROOT/'atlas/data/religion.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(f'Packaged {len(data["records"])} separately typed religion observations.')
if __name__=='__main__':main()
