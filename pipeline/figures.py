"""The figures the reports quote, computed from the shipped data.

The reports used to type these numbers by hand, so they drifted apart: one
file said 114 sparse spread claims and 74 shared cell sets while another said
90 and 53, and the size of the published atlas was quoted four different ways
across the reports. `atlas_figures()` computes them from `atlas/data/`, so
there is one answer, and `banner()` renders the block every report carries.

Run `python -m pipeline.report_figures --write` to refresh the banners.
"""
from __future__ import annotations

import gzip
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'atlas' / 'data'

#: The reports that quote these figures and therefore carry the banner.
REPORTS = (
    'README.md',
    'MAP_CELLS_AND_TIME.md',
    'PRE_ROMAN_BRITAIN.md',
    'REGIONAL_TECHNOLOGY_COVERAGE.md',
    'TECHNOLOGY_MAP_REVIEW.md',
    'milestones-report.md',
    'performance-report.md',
    'review-pass-2026-11-16.md',
    'technology-regions-report.md',
    'technology-report.md',
    'verification.md',
)

#: The reports the pipeline writes. They carry the generated marker as well.
GENERATED_REPORTS = ('build-report.md', 'audit-report.md')

#: The marker that says a file is written by the pipeline.
GENERATED_MARKER = '<!-- GENERATED — do not edit -->'

#: The marker that starts a figures banner.
BANNER_MARKER = '<!-- FIGURES:'


def _load_json(path: Path):
    with open(path, 'r', encoding='utf-8') as handle:
        return json.load(handle)


def _load_gzip_json(path: Path):
    with gzip.open(path, 'rt', encoding='utf-8') as handle:
        return json.load(handle)


def _tree_bytes(path: Path) -> int:
    return sum(item.stat().st_size for item in path.rglob('*') if item.is_file())


def git_commit() -> str:
    """The short commit the figures were taken from, or 'unknown'."""
    try:
        result = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT,
                                capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return 'unknown'
    return result.stdout.strip() or 'unknown'


def data_revision() -> str:
    """The revision of the source data the shipped files were built from."""
    return _load_json(DATA / 'manifest.json').get('revision', 'unknown')


def atlas_figures(data_dir: Path | None = None) -> dict[str, int]:
    """The figures the reports quote, computed from the shipped data."""
    data = Path(data_dir) if data_dir else DATA
    manifest = _load_json(data / 'manifest.json')

    spread = data / 'spread'
    claims = 0
    for shard in sorted(spread.glob('*.json.gz')):
        if shard.name == 'cell-sets.json.gz':
            continue
        claims += len(_load_gzip_json(shard)['claims'])
    cell_sets = len(_load_gzip_json(spread / 'cell-sets.json.gz'))

    cells = _load_json(data / 'map-cells.json')['count']
    technologies = _load_json(data / 'technologies.json')
    entities = _load_json(data / 'entities.json')

    shapes = 0
    seen: set[str] = set()
    for chunk in sorted((data / 'polities').glob('*.json.gz')):
        for row in _load_gzip_json(chunk)['rows']:
            identifier = row[0]['id']
            if identifier not in seen:
                seen.add(identifier)
                shapes += 1

    return {
        'Sparse spread claims': claims,
        'Shared cell sets': cell_sets,
        'S2 land cells': cells,
        'Era chunks': len(manifest['chunks']),
        'Packed era bytes': sum(chunk['bytes'] for chunk in manifest['chunks']),
        'Published atlas bytes': _tree_bytes(ROOT / 'atlas'),
        'Technology packages': len(technologies['packages']),
        'Technology attestations': len(technologies['attestations']),
        'Polity entities': len(entities),
        'Polity shapes': shapes,
    }


def figure_line(figures: dict[str, int] | None = None) -> str:
    """The human-readable line of figures, as it appears in a banner.

    The "as of" marker is the revision of the source data, not of this
    repository: the figures describe the shipped files, so the data revision
    is the thing they are current as of.
    """
    figures = figures if figures is not None else atlas_figures()
    parts = ' · '.join(f'{label}: {value}' for label, value in figures.items())
    return f'> **Figures current as of `{data_revision()[:7]}`** — {parts}'


def banner(figures: dict[str, int] | None = None) -> str:
    """The banner block: a machine-readable comment and a readable line."""
    figures = figures if figures is not None else atlas_figures()
    revision = data_revision()
    return (f'{BANNER_MARKER} current as of data revision {revision}; '
            f'regenerate with `python -m pipeline.report_figures --write` -->\n'
            f'{figure_line(figures)}')


def parse_banner(text: str) -> dict[str, int]:
    """Read the figures back out of a report banner."""
    for line in text.splitlines():
        if not line.startswith('> **Figures current as of'):
            continue
        figures = {}
        for part in line.split('—', 1)[1].split('·'):
            label, _, value = part.partition(':')
            figures[label.strip()] = int(value.strip())
        return figures
    return {}


def stamp_generated(path: Path, figures: dict[str, int] | None = None) -> None:
    """Mark a report as generated and give it a current figures banner.

    The pipeline drafts its reports while it is still writing the published
    data, and the figures include the size of that data, so a banner written
    at draft time is already stale. The reports are restamped once the run
    has finished.
    """
    figures = figures if figures is not None else atlas_figures()
    with open(path, 'r', encoding='utf-8', newline='') as handle:
        text = handle.read()
    newline = '\r\n' if '\r\n' in text else '\n'
    lines = text.replace('\r\n', '\n').split('\n')
    index = 0
    while index < len(lines) and (
            not lines[index].strip()
            or lines[index].startswith(GENERATED_MARKER)
            or lines[index].startswith(BANNER_MARKER)
            or lines[index].startswith('> **Figures current as of')):
        index += 1
    block = [GENERATED_MARKER] + banner(figures).split('\n') + ['']
    with open(path, 'w', encoding='utf-8', newline='') as handle:
        handle.write(newline.join(block + lines[index:]))

