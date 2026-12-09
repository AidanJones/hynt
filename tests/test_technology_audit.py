from pipeline.technology_audit import audit
from pipeline.temporal import day_number


def test_audit_never_turns_one_observation_into_a_whole_region_or_backdates_models():
    tech = {'packages': [{'id':'math'}], 'attestations': [
        {'package':'math','coordinates':[31,30],'date_from':100,'date_to':200}]}
    cells = [{'id':'a','region':'North Africa'},{'id':'b','region':'North Africa'}]
    claims = {'math':{'claims':[
        {'basis':'direct','effective_from':day_number(100),'valid_to':None,'target':'one'},
        {'basis':'regional assumption','effective_from':day_number(2021),'valid_to':day_number(2027),'target':'all'}]}}
    rows = audit(tech,cells,claims,{'one':['a'],'all':['a','b']},[150,2020,2021,2027])['rows']
    assert rows[0]['uncertain_observations'] == 1 and rows[0]['uncovered_cells'] == 1
    assert rows[1]['regional_cells'] == 0 and rows[2]['regional_cells'] == 2
    assert rows[3]['regional_cells'] == 0
