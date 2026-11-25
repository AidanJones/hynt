"""Apply only explicit, cited exact-match identity decisions; never fuzzy merges."""
import json
from functools import lru_cache
from pathlib import Path
from pipeline.curated_schema import validate_crosswalk
from pipeline.validate import require
ROOT=Path(__file__).resolve().parents[1]

@lru_cache(maxsize=1)
def crosswalk():
    """The curated identity crosswalk, checked when it is first read.

    The file used to be read at import time, from a path relative to the
    module rather than to the repository root, and its entries were applied
    without any check. It is read on demand now, and an entry that is not a
    cited, reasoned decision stops the build.
    """
    data=json.loads((ROOT/'pipeline/curated/entity-crosswalk.json').read_text(encoding='utf-8'))
    validate_crosswalk(data)
    return tuple(data)

def apply_identity(properties):
    p=dict(properties)
    original=p.get('source_wikidata',p.get('wikidata',''))
    original_article=p.get('source_wikipedia',p.get('wikipedia',''))
    if 'source_wikidata' in p:
        p.update(entity=original,wikidata=original)
        for key in ['source_wikidata','identity_note','identity_source']:p.pop(key,None)
    if 'source_wikipedia' in p:p['wikipedia']=p.pop('source_wikipedia')
    matches=[r for r in crosswalk() if r['source_entity']==original and r['source_name']==p['name'] and r['source_wikipedia']==original_article]
    require(len(matches)<=1,'Ambiguous curated identity selector')
    if matches:
        r=matches[0]
        p.update(entity=r['entity'],wikidata=r['entity'],source_wikidata=original,identity_note=r['reason'],identity_source=r['source'])
        if r.get('wikipedia'):p.update(source_wikipedia=original_article,wikipedia=r['wikipedia'])
    return p


def entity_index(features):
    entities={};labels={}
    for f in sorted(features,key=lambda f:f['properties'].get('source_record',0)):
        p=f['properties'];e=entities.setdefault(p['entity'],{'id':p['entity'],'name':p['name'],'from':p['from'],'to':p['to']})
        e['from']=min(e['from'],p['from']);e['to']=max(e['to'],p['to'])
        labels.setdefault(p['entity'],set()).add(p['name'])
    for id,names in labels.items():
        if len(names)>1:entities[id]['aliases']=sorted(names)
    return sorted(entities.values(),key=lambda e:e['name'])
