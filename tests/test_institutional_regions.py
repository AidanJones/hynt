import json

import pytest

from pipeline.institutional_regions import CURATED,FRANCE,historical_region


def test_historical_policy_index_is_reproducible_and_links_the_correct_source_shape():
    expected=json.loads((CURATED/'historical-institutional-regions.json').read_text(encoding='utf-8'))['regions'][0]
    actual=historical_region(FRANCE)
    assert json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True)
    assert actual['source_properties']['source_record']==11932
    assert actual['licence']=='CC BY 4.0'
    assert actual['source_revision'] in actual['source_url']
    data=json.loads((CURATED/'technology-coverage.json').read_text(encoding='utf-8'))
    linked=[r for r in data['coverage'] if r['scope'].get('region_ref')==actual['id']]
    assert len(linked)==2
    assert all(r['scope']['geometry']==expected['geometry'] for r in linked)


@pytest.mark.parametrize('selection',[
    {**FRANCE,'polity_id':'missing'},
    {**FRANCE,'year':1700},
    {**FRANCE,'clip_bbox':[-170,-85,-169,-84]},
])
def test_missing_inactive_or_empty_historical_scopes_are_rejected(selection):
    with pytest.raises(ValueError):historical_region(selection)
