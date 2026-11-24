"""The atlas controls must be usable at every viewport.

The layer switcher used to be unreachable below the 650px breakpoint: the
timeline grew to 58% of the viewport, the controls panel was squeezed to 99px,
and none of the nine layer toggles could be clicked. These checks hold the
controls panel, the layer switcher, the search control and the status
indicators to that contract.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tests'))

from harness import (PHONE_VIEWPORT, URL, finish, go_year, launch, open_page, shot,
                     sync_playwright)

SMALL_VIEWPORT = {'width': 639, 'height': 630}

# Every layer the viewer offers, in the order the controls list them.
LAYER_TOGGLES = ['#polity-toggle', '#migration-toggle', '#britain-toggle', '#technology-toggle',
                 '#culture-toggle', '#trade-toggle', '#event-toggle', '#religion-toggle',
                 '#ranking-toggle']

# Each toggle must be hit-testable and inside the panel's visible box. A toggle
# that is merely "visible" to Playwright but covered by the map canvas is not
# reachable by a reader, which is exactly the defect this file pins down.
REACHABLE = """
(selector) => {
  const panel = document.querySelector('#map-controls');
  const box = panel.getBoundingClientRect();
  const client = {top: box.top, bottom: box.top + panel.clientHeight,
                  left: box.left, right: box.left + panel.clientWidth};
  return [...document.querySelectorAll(selector)].map(input => {
    const r = input.getBoundingClientRect();
    const insidePanel = r.bottom > client.top && r.top < client.bottom
      && r.right > client.left && r.left < client.right;
    const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    const reachable = insidePanel && !!hit && (hit === input || input.contains(hit) || hit.contains(input));
    return {id: input.id, insidePanel, reachable,
            coveredBy: reachable ? null : (hit ? hit.tagName + '.' + hit.className : 'nothing')};
  });
}
"""

# The whole switcher -- title, nine toggles and all -- has to fit in the part of
# the panel the reader can see. Scrolling to find a layer is the bug.
SWITCHER_FITS = """
() => {
  const panel = document.querySelector('#map-controls');
  const switcher = panel.querySelector('.layer-switcher');
  const rows = [...switcher.querySelectorAll('.layer-row input[type=checkbox]')];
  const last = rows[rows.length - 1].getBoundingClientRect();
  const visible = {top: panel.getBoundingClientRect().top,
                   bottom: panel.getBoundingClientRect().top + panel.clientHeight};
  return {lastBottom: Math.round(last.bottom), visibleBottom: Math.round(visible.bottom),
          fits: last.bottom <= visible.bottom, switcherHeight: Math.round(switcher.getBoundingClientRect().height)};
}
"""


def check_viewport(page, label):
    page.goto(URL + '/#y=117', wait_until='networkidle')
    page.wait_for_function('window.atlas?.map.loaded()', timeout=60000)
    go_year(page, 117)

    rows = page.evaluate(REACHABLE, '.layer-row input[type=checkbox]')
    assert len(rows) == len(LAYER_TOGGLES), (label, rows)
    unreachable = [r for r in rows if not r['reachable']]
    assert not unreachable, (label, 'unreachable layer toggles', unreachable)

    # Every layer must be on screen at once, not behind a scroll.
    switcher = page.evaluate(SWITCHER_FITS)
    assert switcher['fits'], (label, 'the layer switcher does not fit in the visible panel', switcher)

    # The panel must not collapse to a sliver.
    panel = page.evaluate("""() => {
      const p = document.querySelector('#map-controls');
      return {client: p.clientHeight, scroll: p.scrollHeight};
    }""")
    assert panel['client'] >= 200, (label, 'controls panel is too short', panel)

    # The layer count in the heading must match the real number of layers.
    count = page.locator('.layer-row').count()
    heading = page.locator('.section-title').inner_text()
    assert f'{count:02d}' in heading, (label, 'layer count', heading, count)

    # No two layers may claim the same generic status.
    titles = page.eval_on_selector_all('.live-dot', 'els => els.map(e => e.title)')
    assert len(set(titles)) == len(titles), (label, 'layers share a generic status badge', titles)

    # The controls must be collapsible on every viewport, not only on phones.
    assert page.locator('#controls-toggle').is_visible(), (label, 'no way to hide the controls')
    page.locator('#controls-toggle').click()
    assert page.locator('#map-controls').is_hidden(), (label, 'controls did not hide')
    page.locator('#controls-toggle').click()
    assert page.locator('#map-controls').is_visible(), (label, 'controls did not come back')


def check_search(page):
    page.goto(URL + '/#y=117', wait_until='networkidle')
    page.wait_for_function('window.atlas?.map.loaded()', timeout=60000)

    search = page.locator('#search')
    assert search.get_attribute('role') == 'combobox', 'search is not announced as a combobox'
    assert search.get_attribute('aria-expanded') is not None
    controls = search.get_attribute('aria-controls')
    assert controls, 'search has no aria-controls'
    assert page.locator(f'#{controls}').get_attribute('role') == 'listbox', 'search results are not a listbox'

    label = page.locator('label[for="search"]').inner_text().lower()
    assert 'polity' in label and ('evidence' in label or 'record' in label), label

    search.fill('Roman')
    page.wait_for_function('document.querySelector("#search-results").children.length > 0')
    options = page.eval_on_selector_all('#search-results [role=option]', 'els => els.length')
    assert options > 0, 'search results are not exposed as options'
    assert search.get_attribute('aria-expanded') == 'true'
    search.fill('')
    page.wait_for_function('document.querySelector("#search-results").children.length === 0')


def check_about(page):
    page.goto(URL + '/#y=117', wait_until='networkidle')
    page.wait_for_function('window.atlas?.map.loaded()', timeout=60000)
    about = page.locator('#about')
    labelled = about.get_attribute('aria-labelledby')
    assert labelled, 'the About dialog has no accessible name'
    assert page.locator(f'#{labelled}').count() == 1, 'aria-labelledby points at nothing'


with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser, PHONE_VIEWPORT)
    check_viewport(page, 'phone 390x844')
    shot(page, 'ui-phone.png')

    page.set_viewport_size(SMALL_VIEWPORT)
    check_viewport(page, 'small 639x630')
    shot(page, 'ui-small.png')

    page.set_viewport_size({'width': 1440, 'height': 1000})
    check_viewport(page, 'desktop 1440x1000')
    check_search(page)
    check_about(page)
    shot(page, 'ui-desktop.png')

    finish(page, browser)
    print('Layer toggles reachable at phone, small and desktop viewports; search and About carry accessible names.')
