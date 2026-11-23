from datetime import date
import pytest
from pipeline.storage_study import compact_ledger, restore_ledger, year_start_day


def test_day_coordinate_crosses_bce_ce_without_civil_year_zero():
    assert year_start_day(1) == 0
    assert year_start_day(1) - year_start_day(-1) == 366
    with pytest.raises(ValueError):
        year_start_day(0)
    assert -(2**31) < year_start_day(-300000) < 0
    for year in [4, 100, 400, 1066, 2026]:
        assert year_start_day(year) == (date(year, 1, 1) - date(1, 1, 1)).days


def test_compaction_retains_competing_claims_original_ids_and_source_fields():
    data = {'schema_version': 1, 'method': 'not continuous adoption',
            'cells': {'features': [{'id': 'west'}, {'id': 'east'}]},
            'direct': [{'cell': 'east', 'attestation': 'source-a'}],
            'inferred': [{'cells': ['west', 'east'], 'year': -1, 'attestation': 'source-a', 'polity': {'id': 'original-a'}},
                         {'cells': ['west'], 'year': 1, 'attestation': 'source-b', 'polity': {'id': 'original-b'}}]}
    compact = compact_ledger(data)
    assert restore_ledger(compact, data['cells']) == data
    assert compact['inferred'][0]['cells'] == [0, 1]
