"""A reader finds modern coverage and can inspect its assumptions on the actual map."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

URL = sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8765/'
OUT = Path(__file__).resolve().parents[1]/'test-results'
OUT.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'] if sys.platform=='win32' else ['--enable-unsafe-swiftshader'])
    for name, size in [('desktop',{'width':1440,'height':1000}),('mobile',{'width':390,'height':844})]:
        page = browser.new_page(viewport=size)
        errors = []
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(URL+'#y=262&t=mathematics&l=technology&tc=model',wait_until='networkidle')
        page.wait_for_function('window.atlas?.map.loaded()',timeout=60000)
        page.get_by_role('button',name='Next regional date',exact=True).click()
        expect(page.locator('#year-input')).to_have_value('263 CE')
        page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).some(f=>f.properties.status==="regional")',timeout=60000)
        page.screenshot(path=str(OUT/f'historical-maths-{name}.png'))
        page.goto(URL+'#y=2020&t=mathematics&l=technology&tc=model',wait_until='networkidle')
        page.wait_for_function('window.atlas?.map.loaded()',timeout=60000)
        expect(page.locator('#technology-region-count')).to_contain_text('evidence map cells',timeout=60000)
        page.wait_for_function('window.atlas.map.querySourceFeatures("technology-regions").some(f=>f.properties.status==="regional")')
        assert page.evaluate('window.atlas.map.querySourceFeatures("technology-regions").some(f=>f.properties.status==="unknown")')
        page.get_by_role('button',name='Modern coverage · 2026').click()
        expect(page.locator('#year-input')).to_have_value('2,026 CE')
        page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).some(f=>f.properties.status==="regional")',timeout=60000)
        if name=='mobile' and not page.locator('#map-controls').is_hidden():
            page.get_by_role('button',name='Hide controls',exact=True).click()
        point=page.evaluate('''()=>{const m=window.atlas.map,b=document.querySelector('.timeline').getBoundingClientRect();for(let y=150;y<b.top-5;y+=5)for(let x=innerWidth>650?335:45;x<innerWidth-45;x+=5){if(document.elementFromPoint(x,y)?.closest('button,input,aside,.timeline'))continue;if(m.queryRenderedFeatures([x,y],{layers:['technology-region-fill']}).some(f=>f.properties.status==='regional'))return{x,y};}return null;}''')
        assert point,'Regional shading must be clickable'
        page.mouse.click(**point)
        expect(page.locator('#details')).to_contain_text('Regional availability assumption')
        expect(page.locator('#details')).to_contain_text('not a historical diffusion event')
        assert page.locator('#details a[href*="global-proficiency-framework-gpf-mathematics"]').count()==1
        page.screenshot(path=str(OUT/f'modern-coverage-{name}.png'))
        page.goto(URL+'#y=2026&t=writing&l=technology&tc=model',wait_until='networkidle')
        expect(page.locator('#technology-region-count')).to_contain_text('0 without coverage',timeout=60000)
        page.goto(URL+'#y=2026&t=mathematics&l=technology&tc=evidence',wait_until='networkidle')
        expect(page.locator('#technology-region-count')).to_contain_text('0 regional coverage',timeout=60000)
        assert not errors,errors
        page.goto(URL+'#y=1771&t=mathematics&l=technology&tc=model&c=-76,38,4',wait_until='networkidle')
        if page.locator('#details').is_visible():page.get_by_role('button',name='Close regional technology details',exact=True).click()
        page.wait_for_function('window.atlas?.map.loaded()',timeout=60000)
        page.wait_for_function('window.atlas.map.querySourceFeatures("technology-regions").some(f=>f.properties.id==="s2:6:89c3"&&f.properties.status!=="unknown")',timeout=60000)
        page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).some(f=>f.properties.status==="regional")',timeout=60000)
        if name=='mobile' and not page.locator('#map-controls').is_hidden():page.get_by_role('button',name='Hide controls',exact=True).click()
        page.screenshot(path=str(OUT/f'america-maths-1771-before-{name}.png'))
        point=page.evaluate('''()=>{const m=window.atlas.map,b=document.querySelector('.timeline').getBoundingClientRect();for(let y=155;y<b.top-5;y+=5)for(let x=innerWidth>650?335:45;x<innerWidth-45;x+=5){if(document.elementFromPoint(x,y)?.closest('button,input,aside,.timeline'))continue;if(m.queryRenderedFeatures([x,y],{layers:['technology-region-fill']}).some(f=>f.properties.id==='s2:6:89c3'))return{x,y};}return null;}''')
        assert point,'Historical American coverage must be clickable'
        page.mouse.click(**point)
        expect(page.locator('#details')).to_contain_text('Atlantic North American practical mathematics')
        expect(page.locator('#details')).to_contain_text('Indigenous knowledge did not depend on European arrival')
        assert page.locator('#details a[href*="george-washington"]').count()>=1
        page.screenshot(path=str(OUT/f'america-maths-1771-{name}.png'))
        assert not errors,errors
        page.close()
    browser.close()
print('Modern mathematics/writing, pre-benchmark exclusion, map provenance and evidence-only mode passed on desktop and mobile.')
