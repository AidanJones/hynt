"""Integer-day chronology with explicit Gregorian/Julian calendars and civil BCE."""
import re

from pipeline.chronology import next_civil_year

ISO_DATE = re.compile(r'^(?P<year>[+-]?\d{1,6})-(?P<month>\d{2})-(?P<day>\d{2})$')


def parse_iso_date(text):
    """Parse an ISO date, including a BCE year written with a leading minus.

    A BCE year is a civil year, so ``-500`` is 500 BCE. Year zero is not a
    civil year and is refused here rather than silently shifted.
    """
    match = ISO_DATE.match(text.strip()) if isinstance(text, str) else None
    if match is None:
        raise ValueError(f'Expected an ISO date, got {text!r}')
    year, month, day = int(match['year']), int(match['month']), int(match['day'])
    if year == 0:
        raise ValueError('Civil year must be an integer other than zero')
    return year, month, day


def astronomical(year):
    if type(year) is not int or year == 0:
        raise ValueError('Civil year must be an integer other than zero')
    return year if year > 0 else year + 1


def leap(year, calendar='gregorian'):
    y = astronomical(year)
    return y % 4 == 0 and (calendar == 'julian' or y % 100 != 0 or y % 400 == 0)


def day_number(year, month=1, day=1, calendar='gregorian'):
    if calendar not in ('gregorian', 'julian'):
        raise ValueError('Unsupported calendar')
    y = astronomical(year)
    lengths = [31, 29 if leap(year, calendar) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if type(month) is not int or type(day) is not int or not 1 <= month <= 12 or not 1 <= day <= lengths[month-1]:
        raise ValueError('Invalid calendar date')
    a = (14-month)//12; yy = y+4800-a; mm = month+12*a-3
    jdn = day+(153*mm+2)//5+365*yy+yy//4
    jdn += -(yy//100)+yy//400-32045 if calendar == 'gregorian' else -32083
    return jdn-1721426  # 1 January 1 CE, proleptic Gregorian = 0


def year_bounds(year):
    return day_number(year), day_number(next_civil_year(year))


def civil_year(tick):
    lo,hi=-1000000,1000000
    while lo<hi:
        mid=(lo+hi+1)//2;y=mid-1 if mid<=0 else mid
        if day_number(y)<=tick:lo=mid
        else:hi=mid-1
    return lo-1 if lo<=0 else lo


def occurrence(record):
    """Year ranges are uncertainty envelopes, not periods of continuous use."""
    parts=record.get('date_parts')
    fallback=record.get('year',parts.get('year') if parts else None)
    lo, hi = record.get('date_from', fallback), record.get('date_to', fallback)
    if lo is None or hi is None or lo > hi: raise ValueError('Missing/reversed years')
    calendar = record.get('calendar', 'gregorian')
    if parts:
        y,m=parts['year'],parts['month']
        if not lo<=y<=hi:raise ValueError('Date outside source years')
        if 'day' in parts:
            start=day_number(y,m,parts['day'],calendar);end=start+1;precision='day'
        else:
            start=day_number(y,m,1,calendar)
            end=day_number((1 if y==-1 else y+1) if m==12 else y,1 if m==12 else m+1,1,calendar);precision='month'
        return {'earliest':start,'latest_exclusive':end,'precision':precision,'calendar':calendar,'original':parts}
    if record.get('date'):
        y,m,d = parse_iso_date(record['date'])
        if not lo <= y <= hi: raise ValueError('Date outside source years')
        start=day_number(y,m,d,calendar)
        return {'earliest':start,'latest_exclusive':start+1,'precision':'day','calendar':calendar,'original':record['date']}
    if calendar != 'gregorian': raise ValueError('Year envelopes use the Gregorian coordinate convention')
    return {'earliest':year_bounds(lo)[0],'latest_exclusive':year_bounds(hi)[1],
            'precision':'year' if lo==hi else 'year-range','calendar':'gregorian',
            'qualifier':'circa' if record.get('approximate') else None,
            'original':record.get('source_date',record.get('date_label',{'from':lo,'to':hi})),
            'calendar_note':'Proleptic Gregorian indexing envelope; original historical calendar/epoch is not inferred.'}
