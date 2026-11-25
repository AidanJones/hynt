import copy
import json
from pathlib import Path
import pytest
from pipeline.migrations import enrich, validate

ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'pipeline/curated/migrations.json').read_text(encoding='utf-8'))
def test_migration_evidence_is_valid_and_packaged():
    assert validate(DATA)
    assert json.loads((ROOT/'atlas/data/migrations.json').read_text(encoding='utf-8'))==enrich(DATA)

def test_the_packaged_records_say_whether_their_age_is_calibrated():
    packaged=json.loads((ROOT/'atlas/data/migrations.json').read_text(encoding='utf-8'))
    flagged={r['id']:r.get('age_calibrated') for r in packaged['records'] if 'source_age' in r}
    assert flagged['bacho-kiro'] is True, 'a cal BP age is calibrated'
    assert flagged['later-out-of-africa'] is False, 'an approximate age is not calibrated'
    assert flagged['madjedbebe'] is False, 'an OSL estimate is not calibrated'
    assert flagged['white-sands'] is False, 'an approximate age range is not calibrated'

@pytest.mark.parametrize('fault',['source','age','geometry','range','duplicate'])
def test_inconsistent_migration_evidence_fails(fault):
    data=copy.deepcopy(DATA);record=data['records'][0]
    if fault=='source':record['sources']=[]
    if fault=='age':record['source_age']['oldest']=70000
    if fault=='geometry':record['coordinates']=[[200,5]]
    if fault=='range':record['date_to']=record['date_from']-1
    if fault=='duplicate':data['records'].append(copy.deepcopy(record))
    with pytest.raises(AssertionError):validate(data)
