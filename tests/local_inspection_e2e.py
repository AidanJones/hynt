"""Local catchment fit, actual map clicks, shared links and safe exit."""
from harness import URL, expect, finish, launch, open_context_page, shot, sync_playwright, wait_ready


with sync_playwright() as p:
    browser = launch(p)
    for name, size in [('desktop', {'width': 1440, 'height': 1000}), ('mobile', {'width': 390, 'height': 844})]:
        context, page = open_context_page(browser, size, reduced_motion='reduce')
        try:
            for package, year, claim in [('iron', -599, 'basin:iron-llyn-fawr'), ('paper', 1691, 'basin:paper-rittenhouse')]:
                page.goto(URL + f'/#y={year}&t={package}&l=technology&tc=model', wait_until='networkidle')
                wait_ready(page)
                entry = page.locator(f'[data-reach="{claim}"]')
                expect(entry).to_have_count(1)
                reach = page.locator('#technology-regional-controls>details').filter(has=page.locator('#technology-reach-list'))
                if reach.get_attribute('open') is None:
                    reach.locator('summary').click()
                entry.click()
                before=page.evaluate('[...window.atlas.state.camera]')
                page.get_by_role('button', name='Inspect this contact area ↗', exact=True).click()
                page.wait_for_function('window.atlas.map.getZoom()>7')
                assert page.evaluate('window.atlas.map.getLayoutProperty("technology-region-fill","visibility")==="none"')
                expect(page.locator('#technology-inspection-exit')).to_be_visible()
                expect(page.locator('.map-caption')).to_contain_text('does not improve historical precision')
                page.wait_for_function('id=>window.atlas.map.querySourceFeatures("technology-reach").every(f=>f.properties.id===id)', arg=claim)
                # Exercise a real polygon click without going through its list button.
                page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-reach-fill"]}).length>0')
                point = page.wait_for_function('''()=>{const m=window.atlas.map,b=document.querySelector('.timeline').getBoundingClientRect();for(let y=160;y<b.top-90;y+=6)for(let x=innerWidth>650?340:30;x<innerWidth-35;x+=6){if(m.queryRenderedFeatures([x,y],{layers:['technology-reach-fill']}).length&&!document.elementFromPoint(x,y)?.closest('button,input,aside,.timeline,.map-caption'))return{x,y};}return null;}''').json_value()
                assert point, 'local footprint must be clickable'
                page.mouse.click(**point)
                expect(page.locator('#details')).to_contain_text('Evidence behind this area')
                expect(page.locator('#details')).to_contain_text('Exploratory hypothesis')
                page.get_by_role('button', name='Close spread hypothesis').click()
                shot(page, f'local-contact-{package}-{name}.png')
                shared=page.url
                page.locator('#technology-inspection-exit').click()
                after=page.evaluate('[...window.atlas.state.camera]')
                assert all(abs(a-b)<.001 for a,b in zip(before,after,strict=True)), (before,after)
                # Same-tab navigation must apply the incoming camera before
                # any zoom-limit event can replace it with the outgoing view.
                page.goto(shared,wait_until='networkidle')
                page.wait_for_function('window.atlas.map.getZoom()>7')
                page.reload(wait_until='networkidle')
                wait_ready(page)
                page.wait_for_function('window.atlas.map.getZoom()>7')
                assert page.evaluate('window.atlas.state.technologyInspection') == claim
                page.locator('#technology-inspection-exit').click()
                page.wait_for_function('window.atlas.map.getMaxZoom()===7&&!location.hash.includes("inspect=")')
                assert page.evaluate('window.atlas.map.getLayoutProperty("technology-region-fill","visibility")==="visible"')
            page.goto(URL + '/#y=1691&t=paper&l=technology&tc=model&inspect=basin:missing&c=-75,40,10', wait_until='networkidle')
            wait_ready(page)
            page.wait_for_function('!window.atlas.state.technologyInspection&&window.atlas.map.getMaxZoom()===7')
            finish(page)
        except Exception:
            shot(page, f'local-contact-{name}-failure.png')
            raise
        finally:
            context.close()
    browser.close()
print('Both catchment pilots fit, declutter, open evidence on map clicks, reload and exit safely on desktop/mobile.')
