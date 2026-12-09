"""Real controls: component-specific reach, combined milestones, source drill-down."""
from harness import URL, expect, finish, launch, open_context_page, shot, sync_playwright, wait_ready

with sync_playwright() as p:
    browser = launch(p)
    for name, size in [('desktop', {'width': 1440, 'height': 1000}), ('mobile', {'width': 390, 'height': 844})]:
        context, page = open_context_page(browser, size, reduced_motion='reduce')
        try:
            page.goto(URL + '/#y=-600&t=iron&l=technology&tc=model', wait_until='networkidle')
            wait_ready(page)
            page.get_by_label('Show a component', exact=True).select_option('iron-smelting')
            expect(page.locator('[data-attestation="iron-llyn-fawr"]')).to_have_count(0)
            expect(page.locator('[data-attestation="iron-hammeh"]')).to_have_count(1)
            page.wait_for_function('document.querySelector("#technology-region-count").textContent.includes("possible-reach footprints")')
            assert page.locator('[data-reach="local:iron-llyn-fawr"]').count() == 0
            page.reload(wait_until='networkidle')
            expect(page.locator('#technology-capability')).to_have_value('iron-smelting')
            page.get_by_label('Follow a technology package').select_option('writing')
            expect(page.locator('#technology-capability')).to_have_value('all')
            page.goto(URL + '/#y=43&t=writing&l=technology&tc=model', wait_until='networkidle')
            expect(page.locator('#technology-journey')).to_have_value('milestones')
            page.get_by_role('button', name='Next milestone date', exact=True).click()
            assert page.evaluate('window.atlas.state.year') > 43
            page.goto(URL + '/#y=1689&t=paper&cap=paper-use&l=technology&tc=model&c=-75.22,39.95,7', wait_until='networkidle')
            page.wait_for_function('document.querySelector("#technology-region-count").textContent.includes("possible-reach footprints")')
            assert page.locator('[data-reach="basin:paper-rittenhouse"]').count() == 0
            page.locator('#year-input').fill('1690')
            page.locator('#year-input').press('Enter')
            page.wait_for_function('Array.from(document.querySelectorAll("[data-reach]")).some(e=>e.dataset.reach==="basin:paper-rittenhouse")')
            if name == 'mobile':
                page.get_by_role('button', name='Hide controls', exact=True).click()
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-reach-fill"]}).some(f=>f.properties.id==="basin:paper-rittenhouse")')
            point = page.evaluate('''()=>{const m=window.atlas.map,b=document.querySelector('.timeline').getBoundingClientRect();for(let y=155;y<b.top-15;y+=3)for(let x=innerWidth>650?335:45;x<innerWidth-(innerWidth>650?340:45);x+=3){if(document.elementFromPoint(x,y)?.closest('button,input,aside,.timeline,.map-caption'))continue;if(m.queryRenderedFeatures([x,y],{layers:['technology-reach-fill']}).some(f=>f.properties.id==='basin:paper-rittenhouse'))return{x,y};}return null;}''')
            assert point, 'The catchment footprint must be visible and clickable'
            page.mouse.click(**point)
            # The nearby-supply experiment can overlap the catchment; either
            # map hit must name the real seed, then the list selects its model.
            expect(page.locator('#details')).to_contain_text('Rittenhouse paper mill')
            page.get_by_role('button', name='Close spread hypothesis').click()
            if page.locator('#map-controls').is_hidden():
                page.get_by_role('button', name='Show controls', exact=True).click()
            details = page.locator('#technology-regional-controls>details').filter(has=page.locator('#technology-reach-list'))
            if details.get_attribute('open') is None:
                details.locator('summary').click()
            page.locator('[data-reach="basin:paper-rittenhouse"]').click()
            expect(page.locator('#details')).to_contain_text('Catchment contact · terrain pilot')
            expect(page.locator('#details')).to_contain_text('Paper supply does not establish papermaking')
            assert page.locator('#details a[href*="usgs.gov"]').count() > 0
            shot(page, f'technology-components-{name}.png')
            page.get_by_role('button', name='Close spread hypothesis').click()
            if page.locator('#map-controls').is_hidden():
                page.get_by_role('button', name='Show controls', exact=True).click()
            page.get_by_label('Show a component', exact=True).select_option('paper-making')
            page.wait_for_function('Array.from(document.querySelectorAll("[data-reach]")).every(e=>e.dataset.reach!=="basin:paper-rittenhouse")')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            finish(page)
        finally:
            context.close()
    browser.close()
print('Component filters, regional milestone navigation, catchment dating and source drill-down passed on desktop/mobile.')
