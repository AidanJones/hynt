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


def test_ruff_is_configured_and_run_in_ci():
    assert (ROOT / 'ruff.toml').exists(), 'the pipeline has no ruff configuration'
    config = read('ruff.toml')
    assert 'select' in config, 'the ruff configuration selects no rules'
    workflow = read(WORKFLOW)
    assert 'ruff check' in workflow, 'CI never runs ruff'
    assert 'ruff' in packages(read(DEVELOPMENT)), 'ruff is not a development dependency'


def test_eslint_is_configured_and_run_in_ci():
    assert (ROOT / 'eslint.config.js').exists(), 'the viewer has no eslint configuration'
    config = read('eslint.config.js')
    assert 'export default' in config, 'the eslint configuration is not a flat config'
    assert 'no-undef' in config, 'the eslint configuration does not check undefined names'
    workflow = read(WORKFLOW)
    assert 'eslint' in workflow, 'CI never runs eslint'
    assert 'npm ci' in workflow, 'CI installs the linters ad hoc instead of from the lockfile'


def test_the_lint_tooling_stays_out_of_the_published_atlas():
    """The atlas is served as-is: nothing in it needs installing."""
    manifest = read('package.json')
    assert '"private": true' in manifest, 'the package manifest must not be publishable'
    assert '"dependencies"' not in manifest, (
        'the published atlas must not gain a runtime dependency')
    assert 'node_modules' in read('.gitignore'), 'node_modules must not be committed'


def test_the_lockfile_is_committed():
    """`npm ci` needs the lockfile, so it has to be in the repository."""
    assert (ROOT / 'package-lock.json').exists(), 'the npm lockfile is missing'


def test_the_stylesheets_are_formatted_and_minifiable():
    """The stylesheets were hand-minified, so they could not be reviewed."""
    import json
    scripts = json.loads(read('package.json'))['scripts']
    assert 'format:css' in scripts, 'there is no command to format the stylesheets'
    assert 'check:css' in scripts, 'CI cannot check that the stylesheets stay formatted'
    assert 'minify:css' in scripts, 'there is no minifier step'
    assert (ROOT / 'tools' / 'minify-css.js').exists(), 'the minifier script is missing'
    assert 'dist' in read('.gitignore'), 'the minified output must not be published with the atlas'
    workflow = read(WORKFLOW)
    assert 'prettier --check' in workflow, 'CI never checks the stylesheet formatting'


def test_the_build_is_split_into_readable_stages():
    """`build.main()` mixed fetching, normalisation, chunking and reporting."""
    source = read('pipeline/build.py')
    for stage in ('fetch_archive', 'read_source', 'build_features', 'write_era_chunks',
                  'write_reports', 'run_steps'):
        assert f'def {stage}(' in source, f'pipeline/build.py has no {stage} stage'
    body = source.split('def main():', 1)[1]
    lines = [line for line in body.splitlines() if line.strip()]
    assert len(lines) < 35, 'build.main() is still a monolith'


def test_validation_and_derivation_are_separate():
    """`validate()` used to change the data it was checking."""
    for module in ('technologies.py', 'events.py'):
        source = read(f'pipeline/{module}')
        assert 'def enrich(' in source, f'pipeline/{module} has no enrich step'
    source = read('pipeline/technologies.py')
    assert 'a[\'temporal\']=' not in source, 'validation still writes to the record it checks'
    source = read('pipeline/events.py')
    assert "e['temporal']=" not in source, 'validation still writes to the record it checks'
