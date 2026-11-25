"""The age systems cited by the curated records, and which of them are calibrated.

Not every age in the curated evidence is a calibrated radiocarbon age. Only
`cal BP` is calibrated; the other systems are rounded or luminescence-based
estimates. The 1950 epoch turns all of them into a plotting position, but for
an uncalibrated estimate that position is an approximation and must be
declared as one rather than presented as a date.
"""

BP_EPOCH = 1950

CALIBRATED_SYSTEMS = frozenset({'cal BP'})

KNOWN_SYSTEMS = CALIBRATED_SYSTEMS | frozenset({
    'approximate years ago',
    'ka age estimate, including OSL',
    'approximate age range',
})


def is_calibrated(system):
    """Return True when the age system is calibrated and its date is exact."""
    return system in CALIBRATED_SYSTEMS
