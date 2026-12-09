"""History catalogue, time filters, actual route clicks and technology provenance."""
from harness import URL, expect, finish, launch, open_context_page, shot, sync_playwright, wait_ready

with sync_playwright() as p:
    browser = launch(p)
    for name, size in [('desktop', {'width': 1440, 'height': 1000}), ('mobile', {'width': 390, 'height': 844})]:
        context, page = open_context_page(browser, size, reduced_motion='reduce')
        try:
            page.goto(URL + '/#y=800&l=trade', wait_until='networkidle')
            wait_ready(page)
            page.wait_for_function('window.atlas?.map.getLayer("trade-route-lines")', timeout=60000)
            page.locator('#trade-explorer>summary').click()
            page.get_by_role('button', name='Explore Silk Roads').click()
            expect(page.locator('#details h2')).to_contain_text("Chang'an")
            expect(page.locator('#details')).to_contain_text('schematically')
            assert page.locator('#details a[href*="whc.unesco.org"]').count() == 1
            page.get_by_role('button', name='Close trade route details').click()
            page.get_by_label('Route type', exact=True).select_option('all')
            page.get_by_label('Periods on the map').select_option('history')
            expect(page.locator('[data-trade="santa-fe"]')).to_contain_text('future')
            page.get_by_role('button', name='Fit route overview').click()
            page.wait_for_function('!window.atlas.map.isMoving()')
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["trade-route-lines"]}).some(f=>f.properties.status==="future")')
            if name == 'mobile':
                page.get_by_role('button', name='Hide controls', exact=True).click()
            shot(page, f'trade-history-overview-{name}.png')
            if name == 'mobile':
                page.get_by_role('button', name='Show controls', exact=True).click()
            page.get_by_label('Find a route, place or goods').fill('Santa Fe')
            page.locator('#trade-explorer>details>summary').click()
            expect(page.locator('#trade-list button')).to_have_count(1)
            page.locator('#trade-list button').click()
            expect(page.locator('#year-input')).to_have_value('1,821 CE')
            expect(page.locator('#details')).to_contain_text('Mountain')
            page.get_by_role('button', name='Close trade route details').click()
            if name == 'mobile':
                page.get_by_role('button', name='Hide controls', exact=True).click()
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["trade-route-lines"]}).length>0')
            point = page.evaluate('''()=>{const map=window.atlas.map,top=document.querySelector('.timeline').getBoundingClientRect().top;for(let y=160;y<top-10;y+=2)for(let x=innerWidth>650?340:185;x<innerWidth-(innerWidth>650?340:40);x+=2)if(map.queryRenderedFeatures([x,y],{layers:['trade-route-lines']}).length)return{x,y};return null;}''')
            assert point
            page.mouse.click(**point)
            expect(page.locator('#details h2')).to_contain_text('Santa Fe')
            shot(page, f'trade-routes-{name}.png')
            # Known long closure and precise opening remain distinct from a broad era envelope.
            page.goto(URL + '/#y=1970&l=trade&route=suez', wait_until='networkidle')
            wait_ready(page)
            page.wait_for_function('window.atlas.map.isSourceLoaded("trade-routes")')
            assert not page.evaluate('window.atlas.map.querySourceFeatures("trade-routes").some(f=>f.properties.route==="suez")')
            page.goto(URL + '/#date=1914-08-14%20CE&l=trade&route=panama', wait_until='networkidle')
            wait_ready(page)
            expect(page.locator('#date-input')).to_have_value('1914-08-14 CE')
            assert not page.evaluate('window.atlas.map.querySourceFeatures("trade-routes").length')
            page.get_by_role('button', name='Next day', exact=True).click()
            page.wait_for_function('window.atlas.map.querySourceFeatures("trade-routes").some(f=>f.properties.route==="panama")')
            page.reload(wait_until='networkidle')
            wait_ready(page)
            expect(page.locator('#date-input')).to_have_value('1914-08-15 CE')
            # Paper has an explicitly curated Silk Roads hypothesis, not a generic network join.
            page.goto(URL + '/#y=800&t=paper&l=technology&tc=model', wait_until='networkidle')
            wait_ready(page)
            if page.locator('#map-controls').is_hidden():
                page.get_by_role('button', name='Show controls', exact=True).click()
            page.locator('#technology-regional-controls>details').filter(has=page.locator('#technology-reach-list')).locator('summary').click()
            page.locator('[data-reach="trade:silk-tianshan:paper-china-report"]').click()
            expect(page.locator('#details')).to_contain_text('not a dated spread front')
            assert page.locator('#details a[href*="whc.unesco.org"]').count() == 1
            page.get_by_role('button', name='Explore this trade route’s history').click()
            expect(page.locator('#details h2')).to_contain_text('Tianshan')
            # A route can expire without changing any evidence/polity cells.
            page.goto(URL + '/?case=reach-expiry#y=1600&t=paper&l=technology&tc=model',wait_until='networkidle')
            wait_ready(page)
            expired=page.locator('[data-reach="trade:silk-tianshan:paper-china-report"]')
            expect(expired).to_have_count(1)
            page.locator('#year-input').fill('1601')
            page.locator('#year-input').press('Enter')
            expect(expired).to_have_count(0)
            expect(page.locator('#technology-region-count')).to_contain_text('0 possible-reach footprints')
            page.wait_for_function('window.atlas.map.querySourceFeatures("technology-reach").every(f=>!f.properties.id.startsWith("trade:"))')
            page.locator('#year-input').fill('1600')
            page.locator('#year-input').press('Enter')
            expect(expired).to_have_count(1)
            finish(page)
        except Exception:
            shot(page, f'trade-routes-{name}-failure.png')
            raise
        finally:
            context.close()
    browser.close()
print('Trade-route history, searches, type/time filters, route clicks, canal dates/closures, links and Silk Roads technology provenance passed on desktop/mobile.')
