"""Validation must survive `python -O`.

Bare ``assert`` statements are removed by the Python optimiser, so a build run
with ``-O`` would skip every check in the pipeline. The README promises that
"other validation failures stop the build"; these tests hold the pipeline to
that promise.
"""
import ast
import json
import subprocess
import sys
from pathlib import Path

import pytest

from pipeline.validate import ValidationError, require

ROOT = Path(__file__).resolve().parents[1]
CURATED = ROOT / 'pipeline' / 'curated'


def _load(name):
    return json.loads((CURATED / name).read_text(encoding='utf-8'))


def test_require_raises_validation_error_with_its_message():
    with pytest.raises(ValidationError) as caught:
        require(False, 'the sky is falling')
    assert 'the sky is falling' in str(caught.value)


def test_validation_error_is_a_value_error():
    """Callers that already catch ValueError keep working."""
    with pytest.raises(ValueError):
        require(False, 'boom')


def test_validation_error_is_still_an_assertion_error():
    """Callers written against the previous bare-assert behaviour keep working."""
    with pytest.raises(AssertionError):
        require(False, 'boom')


def test_require_is_silent_when_the_condition_holds():
    assert require(True, 'never raised') is None


def test_require_is_not_stripped_by_optimised_python():
    """`python -O` deletes assert statements; the guard must still fire."""
    code = 'from pipeline.validate import require; require(False, "guard fired under -O")'
    result = subprocess.run([sys.executable, '-O', '-c', code], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode != 0, 'require() was stripped by python -O'
    assert 'guard fired under -O' in result.stderr


def test_no_pipeline_module_uses_a_bare_assert():
    """Every pipeline check must be an explicit raise, not an assert."""
    offenders = []
    for path in sorted((ROOT / 'pipeline').glob('*.py')):
        tree = ast.parse(path.read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if isinstance(node, ast.Assert):
                offenders.append(f'{path.relative_to(ROOT)}:{node.lineno}')
    assert not offenders, 'bare assert statements are stripped by python -O: ' + ', '.join(offenders)


def _layer_cases():
    """(name, curated filename, collection key, validator) for each curated layer."""
    from pipeline import britain, events, migrations, religion, trade_routes

    return [
        ('britain', 'britain.json', 'records', britain.validate),
        ('events', 'events.json', 'events', events.validate),
        ('religion', 'religion.json', 'records', religion.validate),
        ('migrations', 'migrations.json', 'records', migrations.validate),
        ('trade_routes', 'trade-routes.json', 'routes', trade_routes.validate),
    ]


@pytest.mark.parametrize('name,filename,key,validate', _layer_cases(), ids=[c[0] for c in _layer_cases()])
def test_layer_validators_accept_their_own_curated_data(name, filename, key, validate):
    assert validate(_load(filename)) is not None


@pytest.mark.parametrize('name,filename,key,validate', _layer_cases(), ids=[c[0] for c in _layer_cases()])
def test_layer_validators_raise_validation_error(name, filename, key, validate):
    """A missing citation must surface as an explicit ValidationError."""
    broken = _load(filename)
    broken[key][0]['sources'] = ['__missing_source__']
    with pytest.raises(ValidationError):
        validate(broken)


def test_technology_validator_raises_validation_error_for_a_missing_citation():
    from pipeline import technologies

    broken = technologies.load_curated()
    broken['attestations'][0]['sources'] = ['__missing_source__']
    with pytest.raises(ValidationError):
        technologies.validate(broken)


def test_technology_validator_accepts_its_own_curated_data():
    from pipeline import technologies

    assert technologies.validate(technologies.load_curated()) is not None
