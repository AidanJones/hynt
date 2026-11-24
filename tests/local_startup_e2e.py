"""Direct file opens explain the problem; the launcher URL loads the real atlas."""
from pathlib import Path

from harness import (ROOT, URL, expect, finish, ignore_expected_errors, launch, open_page,
                     shot, sync_playwright, wait_ready)

with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser, {'width': 1200, 'height': 900})
    page.goto((ROOT / 'atlas/index.html').as_uri(), wait_until='load')
    expect(page.get_by_role('alert')).to_be_visible()
    expect(page.get_by_role('alert')).to_contain_text('Start Atlas.cmd')
    expect(page.locator('#status')).to_contain_text('Direct file opening is unsupported')
    shot(page, 'direct-file-help.png')
    # Opening the viewer as a file is expected to log a CORS error.
    ignore_expected_errors(page)
    page.goto(URL, wait_until='networkidle')
    expect(page.get_by_role('alert')).to_be_hidden()
    wait_ready(page)
    page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["polity-fill"]}).length>0')
    expect(page.locator('#technology-region-count')).to_contain_text('evidence map cells', timeout=60000)
    shot(page, 'local-http-startup.png')
    finish(page, browser)
print('Direct-file help and real HTTP startup with rendered polygons and inferred technology coverage passed.')
