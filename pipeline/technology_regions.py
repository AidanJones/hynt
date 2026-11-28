"""Build the S2 map cells and the regional technology coverage.

No network research is performed at runtime or by this reproducible builder.
"""
from pathlib import Path

from pipeline.validate import require

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'atlas/data'


def main():
    from pipeline.map_cells import main as map_cells
    from pipeline.spread import main as spread
    cells, manifest = map_cells()
    spread(cells, manifest)
    require(len(cells) > 0, 'The map-cell grid produced no cells')


if __name__ == '__main__':
    main()
