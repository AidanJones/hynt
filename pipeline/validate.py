"""Explicit validation guards that survive `python -O`.

Bare ``assert`` statements are removed by the Python optimiser, so a build run
with ``-O`` would silently skip every check in the pipeline — including the
guarantee that "every chunk reproduces all validated coordinates and properties
exactly". These helpers raise instead, so validation failures stop the build in
every mode.
"""


class ValidationError(ValueError, AssertionError):
    """Raised when curated or derived data fails validation.

    Inherits from both ``ValueError`` and ``AssertionError`` so that callers
    written against the previous bare-``assert`` behaviour keep working, while
    new callers can catch a meaningful exception type. Unlike a bare assert,
    this is never stripped by ``python -O``.
    """


def require(condition, message):
    """Raise :class:`ValidationError` unless ``condition`` is truthy.

    Keeps the call-site ergonomics of ``assert`` while remaining effective
    under ``python -O``. ``message`` should name the offending record so a
    failure is actionable without re-running the build.
    """
    if not condition:
        raise ValidationError(message)
