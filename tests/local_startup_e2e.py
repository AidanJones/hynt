"""Direct file opens explain the problem; the launcher URL loads the real atlas."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
URL=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8765/'
OUT=ROOT/'test-results';OUT.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'] if sys.platform=='win32' else ['--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport={'width':1200,'height':900})
    page.goto((ROOT/'atlas/index.html').as_uri(),wait_until='load')
    expect(page.get_by_role('alert')).to_be_visible()
    expect(page.get_by_role('alert')).to_contain_text('Start Atlas.cmd')
    expect(page.locator('#status')).to_contain_text('Direct file opening is unsupported')
    page.screenshot(path=str(OUT/'direct-file-help.png'))
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(URL,wait_until='networkidle')
    expect(page.get_by_role('alert')).to_be_hidden()
    page.wait_for_function('window.atlas?.map.loaded()',timeout=60000)
    page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["polity-fill"]}).length>0')
    expect(page.locator('#technology-region-count')).to_contain_text('evidence map cells', timeout=60000)
    assert not errors,errors
    page.screenshot(path=str(OUT/'local-http-startup.png'))
    browser.close()
print('Direct-file help and real HTTP startup with rendered polygons and inferred technology coverage passed.')
