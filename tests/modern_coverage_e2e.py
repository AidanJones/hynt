"""A reader finds modern coverage and can inspect its assumptions on the actual map."""
from harness import URL, expect, finish, launch, open_page, shot, sync_playwright, wait_ready

with sync_playwright() as p:
    browser = launch(p)
    for name, size in [('desktop', {'width': 1440, 'height': 1000}), ('mobile', {'width': 390, 'height': 844})]:
        page = open_page(browser, size)
        page.goto(URL + '#y=262&t=mathematics&l=technology&tc=model&journey=evidence', wait_until='networkidle')
        wait_ready(page)
        page.get_by_role('button', name='Next regional date', exact=True).click()
        expect(page.locator('#year-input')).to_have_value('263 CE')
        page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).some(f=>f.properties.status==="regional")', timeout=60000)
        shot(page, f'historical-maths-{name}.png')
        page.goto(URL + '#y=2020&t=mathematics&l=technology&tc=model', wait_until='networkidle')
        wait_ready(page)
        expect(page.locator('#technology-region-count')).to_contain_text('evidence map cells', timeout=60000)
        page.wait_for_function('window.atlas.map.querySourceFeatures("technology-regions").some(f=>f.properties.status==="regional")')
        page.wait_for_function('window.atlas.map.querySourceFeatures("technology-regions").some(f=>f.properties.status==="unknown")')
        page.get_by_role('button', name='Modern coverage · 2026').click()
        expect(page.locator('#year-input')).to_have_value('2,026 CE')
        page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).some(f=>f.properties.status==="regional")', timeout=60000)
        if name == 'mobile' and not page.locator('#map-controls').is_hidden():
            page.get_by_role('button', name='Hide controls', exact=True).click()
        point = page.evaluate('''()=>{const m=window.atlas.map,b=document.querySelector('.timeline').getBoundingClientRect();for(let y=150;y<b.top-5;y+=5)for(let x=innerWidth>650?335:45;x<innerWidth-45;x+=5){if(document.elementFromPoint(x,y)?.closest('button,input,aside,.timeline'))continue;if(m.queryRenderedFeatures([x,y],{layers:['technology-region-fill']}).some(f=>f.properties.status==='regional'))return{x,y};}return null;}''')
        assert point, 'Regional shading must be clickable'
        page.mouse.click(**point)
        expect(page.locator('#details')).to_contain_text('Regional availability assumption')
        expect(page.locator('#details')).to_contain_text('not a historical diffusion event')
        assert page.locator('#details a[href*="global-proficiency-framework-gpf-mathematics"]').count() == 1
        shot(page, f'modern-coverage-{name}.png')
        page.goto(URL + '#y=2026&t=writing&l=technology&tc=model', wait_until='networkidle')
        expect(page.locator('#technology-region-count')).to_contain_text('0 without coverage', timeout=60000)
        page.goto(URL + '#y=2026&t=mathematics&l=technology&tc=evidence', wait_until='networkidle')
        expect(page.locator('#technology-region-count')).to_contain_text('regional coverage', timeout=60000)
        page.wait_for_function('window.atlas.map.querySourceFeatures("technology-reach").length===0')
        page.wait_for_function('window.atlas.map.querySourceFeatures("technology-regions").some(f=>f.properties.status==="unknown")')
        page.goto(URL + '#y=1771&t=mathematics&l=technology&tc=model&c=-76,38,4', wait_until='networkidle')
        if page.locator('#details').is_visible():
            page.get_by_role('button', name='Close regional technology details', exact=True).click()
        wait_ready(page)
        page.wait_for_function('window.atlas.map.querySourceFeatures("technology-regions").some(f=>f.properties.id==="s2:6:89c3"&&f.properties.status!=="unknown")', timeout=60000)
        page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).some(f=>f.properties.status==="regional")', timeout=60000)
        if name == 'mobile' and not page.locator('#map-controls').is_hidden():
            page.get_by_role('button', name='Hide controls', exact=True).click()
        shot(page, f'america-maths-1771-before-{name}.png')
        point = page.evaluate('''()=>{const m=window.atlas.map,b=document.querySelector('.timeline').getBoundingClientRect();for(let y=155;y<b.top-5;y+=5)for(let x=innerWidth>650?335:45;x<innerWidth-45;x+=5){if(document.elementFromPoint(x,y)?.closest('button,input,aside,.timeline'))continue;if(m.queryRenderedFeatures([x,y],{layers:['technology-region-fill']}).some(f=>f.properties.id==='s2:6:89c3'))return{x,y};}return null;}''')
        assert point, 'Historical American coverage must be clickable'
        page.mouse.click(**point)
        expect(page.locator('#details')).to_contain_text('Atlantic North American practical mathematics')
        expect(page.locator('#details')).to_contain_text('Indigenous knowledge did not depend on European arrival')
        assert page.locator('#details a[href*="george-washington"]').count() >= 1
        shot(page, f'america-maths-1771-{name}.png')
        finish(page)
        page.close()
    browser.close()
print('Modern mathematics/writing, pre-benchmark exclusion, map provenance and evidence-only mode passed on desktop and mobile.')
