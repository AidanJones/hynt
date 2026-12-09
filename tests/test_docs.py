"""The reports must agree with the data they describe.

The reports quote the same handful of figures — how many sparse spread claims
there are, how many shared cell sets, how many bytes the era files take — and
they used to be typed by hand, so they drifted apart: one file said 114
claims and 74 cell sets while another said 90 and 53, and the size of the
published atlas was quoted four different ways.

`pipeline.figures` computes the numbers from the shipped data. These tests
check that the reports quote those numbers, that the generated reports say
they are generated, and that the README and the CI workflow agree about
which checks run.
"""
import gzip
import json
import re
from pathlib import Path

from pipeline.figures import (BANNER_MARKER, GENERATED_MARKER, GENERATED_REPORTS, REPORTS,
                              ROOT, atlas_figures, parse_banner, stamp_generated)

README = ROOT / 'README.md'
WORKFLOW = ROOT / '.github' / 'workflows' / 'pages.yml'
BEADS = ROOT / '.beads' / 'issues.jsonl'

# Figures that were true of an earlier build and must not be presented as
# current. A dated measurement may still quote its own number, but it has to
# say that it is dated.
STALE_FIGURES = (
    '90 sparse claims',
    '53 shared cell sets',
    '52 shared cell sets',
    '32 attestations',
    '13.4 MB',
    'the 5 MB byte budget',
)


def read(path: Path) -> str:
    return path.read_text(encoding='utf-8')


def test_the_figures_are_computed_from_the_shipped_data():
    """Cross-check the figures module against the files it reads."""
    figures = atlas_figures()
    spread = ROOT / 'atlas' / 'data' / 'spread'
    claims = 0
    cell_sets = 0
    for shard in sorted(spread.glob('*.json.gz')):
        with gzip.open(shard, 'rt', encoding='utf-8') as handle:
            payload = json.load(handle)
        if shard.name == 'cell-sets.json.gz':
            cell_sets = len(payload)
        else:
            claims += len(payload['claims'])
    manifest = json.loads(read(ROOT / 'atlas' / 'data' / 'manifest.json'))
    assert figures['Sparse spread claims'] == claims
    assert figures['Shared cell sets'] == cell_sets
    assert figures['Era chunks'] == len(manifest['chunks'])
    assert figures['Packed era bytes'] == sum(chunk['bytes'] for chunk in manifest['chunks'])
    assert figures['Published atlas bytes'] > 0


def test_every_report_quotes_the_current_figures():
    figures = atlas_figures()
    for name in REPORTS:
        text = read(ROOT / name)
        assert BANNER_MARKER in text, f'{name} carries no figures banner'
        assert parse_banner(text) == figures, f'{name} quotes figures that are not the current ones'


def test_the_generated_reports_say_they_are_generated():
    figures = atlas_figures()
    for name in GENERATED_REPORTS:
        text = read(ROOT / name)
        assert text.startswith(GENERATED_MARKER), f'{name} is not marked as generated'
        assert parse_banner(text) == figures, f'{name} quotes figures that are not the current ones'


def test_the_pipeline_writes_the_generated_marker():
    for module in ('build.py', 'audit.py'):
        source = read(ROOT / 'pipeline' / module)
        assert 'GENERATED_MARKER' in source, f'pipeline/{module} does not write the marker'
        assert 'figures_banner' in source, f'pipeline/{module} does not write the figures banner'


def test_the_pipeline_restamps_the_generated_reports_when_it_finishes():
    """The figures include the size of the data, which is still growing.

    The build drafts its report before the later steps have written their
    files, so the banner has to be restamped once the run is over.
    """
    for module in ('build.py', 'reconcile.py'):
        source = read(ROOT / 'pipeline' / module)
        assert 'stamp_generated' in source, f'pipeline/{module} does not restamp the generated reports'


def test_stamping_a_generated_report_replaces_the_old_banner(tmp_path):
    path = tmp_path / 'report.md'
    path.write_text(
        f'{GENERATED_MARKER}\n{BANNER_MARKER} stale\n'
        '> **Figures current as of `0000000`** — Old: 1\n\n# Title\n\nBody.\n',
        encoding='utf-8')
    stamp_generated(path)
    text = path.read_text(encoding='utf-8')
    assert text.startswith(GENERATED_MARKER)
    assert 'Old: 1' not in text, 'the stale banner must be replaced'
    assert parse_banner(text) == atlas_figures()
    assert '# Title' in text, 'the body of the report must survive'
    assert 'Body.' in text


def test_stamping_a_generated_report_twice_changes_nothing(tmp_path):
    path = tmp_path / 'report.md'
    path.write_text('# Title\n\nBody.\n', encoding='utf-8')
    stamp_generated(path)
    once = path.read_text(encoding='utf-8')
    stamp_generated(path)
    assert path.read_text(encoding='utf-8') == once


def test_stamping_keeps_windows_line_endings(tmp_path):
    path = tmp_path / 'report.md'
    path.write_bytes(b'# Title\r\n\r\nBody.\r\n')
    stamp_generated(path)
    raw = path.read_bytes()
    assert b'\r\n' in raw
    assert raw.count(b'\n') == raw.count(b'\r\n'), 'every newline must stay a CRLF'


def test_no_report_presents_a_stale_figure_as_current():
    for name in list(REPORTS) + list(GENERATED_REPORTS):
        text = read(ROOT / name)
        for stale in STALE_FIGURES:
            assert stale not in text, f'{name} still quotes {stale!r} as if it were current'


def test_the_readme_and_ci_agree_about_the_checks():
    def scripts(text):
        return set(re.findall(r'tests/([\w-]+\.py)', text))

    assert scripts(read(README)) == scripts(read(WORKFLOW)), (
        'the README and the CI workflow do not run the same scripts')


def test_the_readme_points_at_a_live_beads_task():
    readme = read(README)
    assert 'hynt-deep' not in readme.split('## Task tracking')[1], 'a closed task is still listed as live'
    issues = [json.loads(line) for line in read(BEADS).splitlines() if line.strip()]
    live = [issue['id'] for issue in issues if issue.get('status') not in ('closed',)]
    assert live, 'the Beads snapshot lists no live tasks'
    example = re.search(r'bd show (hynt-[\w-]+)', readme)
    assert example and example.group(1) in live, 'the README task example does not point at a live task'
    for identifier in live:
        assert identifier in readme, f'the README does not mention the live task {identifier}'
