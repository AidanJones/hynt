"""A held-out date must not help choose its own model or a nearby training date."""
import copy
import json

import pytest

from pipeline.arrival_validation import DATA, OUTPUT, block, distance, evaluate, import_workbook, point, sites_hash, validate_sites


def sample():
    return [dict(source_row=i+40, latitude=lat, longitude=lon, cal_bp=10000-i*120,
                 cal_sd=50, source_region='Europe') for i, (lon, lat) in enumerate(
                     [(5, 45), (5.1, 45), (15, 45), (25, 45), (35, 45), (45, 45),
                      (5, 55), (15, 55), (25, 55), (35, 55), (45, 55)])]


def test_held_out_dates_and_uncertainty_cannot_select_their_own_model():
    sites = sample()
    first = evaluate(sites)
    changed = copy.deepcopy(sites)
    for site in changed:
        if block(site) == (0, 4):
            site['cal_bp'] += 2000
            site['cal_sd'] = 1000
    second = evaluate(changed)
    a = next(f for f in first['folds'] if f['block'] == [0, 4])
    b = next(f for f in second['folds'] if f['block'] == [0, 4])
    assert a['model'] == b['model']
    assert [r['predicted_cal_bp'] for r in first['predictions'] if r['block'] == [0, 4]] == [
        r['predicted_cal_bp'] for r in second['predictions'] if r['block'] == [0, 4]]


def test_spatial_buffer_excludes_close_sites_across_block_boundary():
    sites = sample()
    sites[0].update(longitude=9.99)
    sites[2].update(longitude=10.01)
    result = evaluate(sites)
    first = next(r for r in result['predictions'] if r['source_row'] == 40)
    assert first['nearest_training_row'] != 42


def test_duplicate_coordinates_stay_in_same_fold_and_arabia_is_not_repaired():
    sites = sample()
    sites[1].update(longitude=sites[0]['longitude'], latitude=sites[0]['latitude'])
    sites.append(dict(sites[0], source_row=900, source_region='Arabia', cal_bp=12000))
    result = evaluate(sites)
    assert result['n_excluded'] == 1
    assert not any(r['source_row'] == 900 for r in result['predictions'])
    assert result['predictions'][0]['block'] == result['predictions'][1]['block']


@pytest.mark.parametrize('key,value', [('cal_bp', float('nan')), ('cal_sd', -1), ('latitude', 91)])
def test_invalid_source_dates_and_coordinates_fail_instead_of_disappearing(key, value):
    sites = sample()
    sites[0][key] = value
    with pytest.raises(ValueError):
        validate_sites(sites)


def test_published_evaluation_preserves_source_scope_and_spatial_separation():
    data = json.loads(DATA.read_text(encoding='utf-8'))
    report = json.loads(OUTPUT.read_text(encoding='utf-8'))
    sites = {s['source_row']: s for s in data['sites']}
    assert len(sites) == 765
    assert (report['n_evaluated'], report['n_excluded']) == (735, 30)
    assert data['source']['columns']['cal_bp'] == 'L'
    assert report['protocol']['normalized_sites_sha256'] == sites_hash(data['sites'])
    assert all(k not in sites[40] for k in ('HOA1', 'distance'))
    assert any(s['uncal_sd'] is None for s in sites.values())
    assert {r['source_row'] for r in report['predictions']} == {
        i for i, s in sites.items() if s['source_region'] != 'Arabia'}
    for row in report['predictions']:
        site, nearest = sites[row['source_row']], sites[row['nearest_training_row']]
        assert block(site) != block(nearest)
        assert distance(point(site), point(nearest)) >= 200


def test_changed_workbook_is_rejected_before_any_rows_are_imported(tmp_path):
    source = tmp_path / 'changed.xls'
    source.write_bytes(b'an unreviewed source revision')
    with pytest.raises(ValueError, match='checksum changed'):
        import_workbook(source)
