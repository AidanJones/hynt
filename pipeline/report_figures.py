"""Refresh the figures banner in every report.

Usage:
    python -m pipeline.report_figures            # print the current figures
    python -m pipeline.report_figures --write     # refresh the banner in every report

The figures are computed from the shipped data by `pipeline.figures`, so the
reports cannot drift apart again: the banner is regenerated from the data
rather than typed by hand.
"""
import sys

from pipeline.figures import (BANNER_MARKER, GENERATED_REPORTS, REPORTS, ROOT, atlas_figures,
                              banner, figure_line, stamp_generated)


def apply_banner(text: str, block: str) -> str:
    """Replace the banner in a report, or insert one after its title."""
    newline = '\r\n' if '\r\n' in text else '\n'
    lines = text.replace('\r\n', '\n').split('\n')
    index = next((i for i, line in enumerate(lines) if line.startswith(BANNER_MARKER)), None)
    if index is None:
        insert = 0
        for position, line in enumerate(lines):
            if line.startswith('#'):
                insert = position + 1
                break
        # Keep the blank line that follows the title and put the banner, then
        # one more blank line, in front of the text.
        while insert < len(lines) and lines[insert].strip() == '':
            insert += 1
        lines[insert:insert] = block.split('\n') + ['']
    else:
        end = index + 1
        if end < len(lines) and lines[end].startswith('> **Figures current as of'):
            end += 1
        lines[index:end] = block.split('\n')
    return newline.join(lines)


def main() -> int:
    figures = atlas_figures()
    if '--write' in sys.argv:
        block = banner(figures)
        for name in REPORTS:
            path = ROOT / name
            if not path.exists():
                print(f'skipped {name}: not found')
                continue
            with open(path, 'r', encoding='utf-8', newline='') as handle:
                text = handle.read()
            updated = apply_banner(text, block)
            if updated != text:
                with open(path, 'w', encoding='utf-8', newline='') as handle:
                    handle.write(updated)
                print(f'updated {name}')
            else:
                print(f'unchanged {name}')
        # The generated reports carry the same banner. They are written by the
        # pipeline, but the figures they quote change whenever the published
        # atlas does, so they are stamped here too.
        for name in GENERATED_REPORTS:
            path = ROOT / name
            if not path.exists():
                print(f'skipped {name}: not found')
                continue
            before = path.read_text(encoding='utf-8')
            stamp_generated(path, figures)
            if path.read_text(encoding='utf-8') != before:
                print(f'updated {name}')
            else:
                print(f'unchanged {name}')
    print(figure_line(figures))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
