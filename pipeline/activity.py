"""Source-bounded activity is separate from an observation's dating uncertainty."""
from pipeline.temporal import day_number, year_bounds
from pipeline.validate import require


def activity_window(activity, source_ids):
    allowed = {'from_year', 'through_year', 'start_parts', 'end_parts', 'kind', 'note', 'sources', 'end_reason'}
    require(isinstance(activity, dict) and set(activity) <= allowed, 'Invalid activity fields')
    require({'from_year', 'through_year', 'kind', 'note', 'sources'} <= set(activity), 'Incomplete activity')
    start, end = activity['from_year'], activity['through_year']
    require(type(start) is int and type(end) is int and start != 0 and end != 0
            and -10000 <= start <= end <= 2026, 'Invalid activity years')
    require(activity['kind'] in ('production', 'cultivation', 'husbandry', 'snapshot'), 'Unknown activity kind')
    require(activity.get('end_reason') in (None, 'ceased'), 'Unknown activity end reason')
    require(activity.get('end_reason') != 'ceased' or activity['kind'] != 'snapshot', 'A statistical snapshot does not prove cessation')
    require(isinstance(activity['note'], str) and activity['note'].strip(), 'Activity needs its scope limits')
    require(isinstance(activity['sources'], list) and activity['sources']
            and all(s in source_ids for s in activity['sources']), 'Activity needs known sources')
    lo, hi = year_bounds(start)[0], year_bounds(end)[1]
    for key, year in [('start_parts', start), ('end_parts', end)]:
        if key in activity:
            parts = activity[key]
            require(isinstance(parts, dict) and set(parts) == {'year', 'month', 'day'}
                    and all(type(v) is int for v in parts.values())
                    and parts['year'] == year, 'Activity date parts must match their boundary year')
            value = day_number(**parts)
            if key == 'start_parts':
                lo = value
            else:
                hi = value + 1  # Last documented day is inclusive; ledger ends are exclusive.
    require(lo < hi, 'Empty or reversed activity interval')
    return dict(activity, effective_from=lo, valid_to=hi)
