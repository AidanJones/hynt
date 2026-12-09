import copy
import pytest
from pipeline.technologies import load_curated,validate
from pipeline.temporal import occurrence,day_number


def test_components_distinguish_crop_species_steel_and_printing_processes():
    data=load_curated();records={a['id']:a for a in data['attestations']}
    assert {'farming-maize','farming-squash'}<=set(records['farming-balsas']['capabilities'])
    assert 'farming-maize' not in records['farming-middle-east']['capabilities']
    assert records['iron-jamshedpur-steel']['capabilities']==['iron-steelmaking']
    assert occurrence(records['iron-jamshedpur-steel'])['earliest']==day_number(1912,2,16)
    assert records['iron-jamshedpur-steel']['approximate'] is False
    assert occurrence(records['iron-jamshedpur-furnace'])['precision']=='year'
    assert records['printing-diamond-sutra']['capabilities']==['printing-woodblock']
    assert records['printing-diamond-sutra']['polity_eligible'] is False
    bad=copy.deepcopy(data)
    next(a for a in bad['attestations'] if a['id']=='farming-balsas')['capabilities'].remove('farming-cultivation')
    with pytest.raises(ValueError,match='parent capability'):validate(bad)
