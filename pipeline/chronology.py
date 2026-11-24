"""Shared civil-year arithmetic; scientific BP uses the fixed 1950 CE epoch.

Three year conventions meet in this project and they must not be confused:

* **Astronomical year** — counts years with a year zero, so 1 CE is 1 and the
  year before it is 0. ``astronomical_to_civil`` converts it to a civil year.
* **Civil year** — counts years with no year zero, so 1 BCE is -1 and 1 CE is 1.
* **Civil ordinal** — a contiguous count of civil years that excludes the year
  zero gap, so 1 CE is 0, 1 BCE is -1 and 100 BCE is -100. ``civil_ordinal``
  provides it; it is the right helper for measuring a span of civil years.

The previous ``civil()`` helper was named too closely to the civil ordinal
while meaning the astronomical conversion, which invited a one-year mistake on
every BCE span. The names below are deliberately distinct.
"""

BP_EPOCH = 1950


def astronomical_to_civil(year):
    """Convert an astronomical year number to a civil year.

    1 -> 1 CE, 0 -> 1 BCE, -1 -> 2 BCE.
    """
    return year if year > 0 else year - 1


def civil_ordinal(year):
    """Return the contiguous ordinal of a civil year, counting back from 1 CE.

    1 CE -> 0, 2 CE -> 1, 1 BCE -> -1, 100 BCE -> -100. The year zero gap is
    collapsed, so the difference between two ordinals is the number of civil
    years between them.
    """
    return year if year < 0 else year - 1


def next_civil_year(year):
    """Return the civil year after ``year``, skipping the year zero."""
    return 1 if year == -1 else year + 1


def bp_to_civil(years_before_present):
    """Convert a BP age (before 1950 CE) to a civil year."""
    return astronomical_to_civil(BP_EPOCH - years_before_present)
