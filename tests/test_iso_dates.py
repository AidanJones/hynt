"""An ISO date must be able to say that it is BCE.

`'-500-01-01'.split('-')` yields four parts, so every ISO date parser in the
pipeline refused a BCE date outright. All current dated records are CE, so the
defect was latent — but the atlas spans years from -3400 to 2026, and the
events, campaigns and trade routes all accept a dated record.
"""
import pytest

from pipeline import events, trade_routes
from pipeline.temporal import day_number, occurrence, parse_iso_date


def test_a_ce_date_is_parsed():
    assert parse_iso_date('1066-09-20') == (1066, 9, 20)


def test_a_bce_date_is_parsed():
    assert parse_iso_date('-500-01-01') == (-500, 1, 1)


def test_a_bce_date_is_a_civil_year():
    year, month, day = parse_iso_date('-500-01-01')
    assert day_number(year, month, day) == day_number(-500, 1, 1)


def test_the_year_zero_is_not_a_civil_year():
    with pytest.raises(ValueError, match='zero'):
        parse_iso_date('0000-01-01')


def test_a_malformed_date_is_refused():
    with pytest.raises(ValueError, match='ISO date'):
        parse_iso_date('20 November 1066')


def test_a_bce_date_becomes_a_day_number_envelope():
    result = occurrence({'date': '-500-01-01', 'date_from': -500, 'date_to': -500})
    assert result['earliest'] == day_number(-500, 1, 1)
    assert result['latest_exclusive'] == day_number(-500, 1, 1) + 1
    assert result['precision'] == 'day'


def test_a_bce_date_outside_its_envelope_is_refused():
    with pytest.raises(ValueError, match='outside source years'):
        occurrence({'date': '-500-01-01', 'date_from': -499, 'date_to': -499})


def test_a_bce_event_is_accepted_and_timed():
    data = {
        'schema_version': 1,
        'events': [{
            'id': 'bce-event', 'name': 'A BCE event', 'year': -500,
            'date': '-500-03-15', 'category': 'political', 'importance': 2,
            'coordinates': [10, 20], 'summary': 'summary', 'sources': ['eh-1066'],
        }],
        'campaigns': [],
        'relations': [],
        'sources': {'eh-1066': {
            'title': 'T', 'author': 'A', 'locator': 'L', 'url': 'https://example.org/x'}},
    }
    events.validate(data)
    data = events.enrich(data)
    temporal = data['events'][0]['temporal']
    assert temporal['earliest'] == day_number(-500, 3, 15)


def test_a_bce_campaign_waypoint_is_accepted_and_ordered():
    data = {
        'schema_version': 1,
        'events': [],
        'campaigns': [{
            'id': 'bce-campaign', 'name': 'A BCE campaign', 'year': -500,
            'attacker': 'a', 'defender': 'd', 'outcome': 'o', 'summary': 'summary',
            'waypoints': [
                {'date': '-500-02-01', 'coordinates': [1, 2]},
                {'date': '-500-05-01', 'coordinates': [3, 4]},
            ],
            'sources': ['eh-1066'],
        }],
        'relations': [],
        'sources': {'eh-1066': {
            'title': 'T', 'author': 'A', 'locator': 'L', 'url': 'https://example.org/x'}},
    }
    events.validate(data)
    data = events.enrich(data)
    waypoints = data['campaigns'][0]['waypoints']
    assert waypoints[0]['temporal']['earliest'] < waypoints[1]['temporal']['earliest']


def test_bce_campaign_waypoints_must_still_increase():
    data = {
        'schema_version': 1,
        'events': [],
        'campaigns': [{
            'id': 'bce-campaign', 'name': 'A BCE campaign', 'year': -500,
            'attacker': 'a', 'defender': 'd', 'outcome': 'o', 'summary': 'summary',
            'waypoints': [
                {'date': '-500-05-01', 'coordinates': [1, 2]},
                {'date': '-500-02-01', 'coordinates': [3, 4]},
            ],
            'sources': ['eh-1066'],
        }],
        'relations': [],
        'sources': {'eh-1066': {
            'title': 'T', 'author': 'A', 'locator': 'L', 'url': 'https://example.org/x'}},
    }
    with pytest.raises(ValueError, match='increase'):
        events.validate(data)


def test_a_bce_trade_route_start_date_is_accepted():
    data = {
        'schema_version': 1,
        'routes': [{
            'id': 'bce-route', 'name': 'A BCE route', 'from': -200, 'to': -100,
            'start_date': '-200-04-01', 'kind': 'land', 'summary': 'summary',
            'caveat': 'caveat', 'date_label': 'label', 'period_note': 'note',
            'goods': ['silk'],
            'segments': [{
                'name': 'segment', 'places': ['A', 'B'],
                'coordinates': [[10, 20], [30, 40]],
            }],
            'sources': ['silk-east'],
        }],
        'sources': {'silk-east': {
            'title': 'T', 'author': 'A', 'locator': 'L', 'url': 'https://example.org/x'}},
    }
    trade_routes.validate(data)
    assert data['routes'][0]['time']['from_day'] == day_number(-200, 4, 1)
