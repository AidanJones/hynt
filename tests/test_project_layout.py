"""The repository's own tooling must match what it claims.

The requirements file pinned `future`, a Python 2 backport that nothing in the
repository imports, and mixed runtime dependencies with development ones. The
README described `pipeline.package` as a converter that no longer converts
anything on the current tree. And the CI workflow never rebuilt the data it
publishes, so a broken pipeline passed CI and failed only at release time.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RUNTIME = 'pipeline/requirements.txt'
DEVELOPMENT = 'pipeline/requirements-dev.txt'
WORKFLOW = '.github/workflows/pages.yml'


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


def packages(text):
    return {line.split('==')[0].strip().lower()
            for line in text.splitlines()
            if line.strip() and not line.startswith('#') and not line.startswith('-')}


def test_the_requirements_are_split_into_runtime_and_development():
    runtime = packages(read(RUNTIME))
    development = packages(read(DEVELOPMENT))
    assert runtime, 'the runtime requirements are empty'
    assert development, 'the development requirements are empty'
    assert 'pytest' not in runtime, 'pytest is a development dependency'
    assert 'playwright' not in runtime, 'playwright is a development dependency'
    assert 'pytest' in development and 'playwright' in development


def test_the_python_two_backport_is_gone():
    for path in (RUNTIME, DEVELOPMENT):
        assert 'future' not in packages(read(path)), f'{path} still pins the future backport'


def test_the_development_requirements_include_the_runtime_ones():
    assert '-r requirements.txt' in read(DEVELOPMENT), 'the development install must include the runtime dependencies'


def test_the_readme_describes_the_packaging_command_as_it_behaves():
    readme = read('README.md')
    assert 'pipeline.package' in readme
    assert 'already current' in readme, (
        'the README still presents pipeline.package as a converter for the current tree')


def test_ci_rebuilds_the_data_it_publishes():
    workflow = read(WORKFLOW)
    assert 'pipeline.build' in workflow, 'CI never rebuilds the published data'
    assert 'git diff --exit-code atlas/data' in workflow, (
        'CI does not assert that the rebuilt data matches the committed data')
