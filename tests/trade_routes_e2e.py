"""History catalogue, time filters, actual route clicks and technology provenance."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
URL=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8001'
OUT=Path(__file__).resolve().parents[1]/'test-results';OUT.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'] if sys.platform=='win32' else ['--enable-unsafe-swiftshader'])
    for name,size in [('desktop',{'width':1440,'height':1000}),('mobile',{'width':390,'height':844})]:
        context=browser.new_context(viewport=size,reduced_motion='reduce');page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        try:
            page.goto(URL+'/#y=800&l=trade',wait_until='networkidle');page.wait_for_function('window.atlas?.map.getLayer("trade-route-lines")',timeout=60000)
            page.locator('#trade-explorer>summary').click();page.get_by_role('button',name='Explore Silk Roads').click()
            expect(page.locator('#details h2')).to_contain_text("Chang'an")
            expect(page.locator('#details')).to_contain_text('schematically')
            assert page.locator('#details a[href*="whc.unesco.org"]').count()==1
            page.get_by_role('button',name='Close trade route details').click()
            page.get_by_label('Route type',exact=True).select_option('all')
            page.get_by_label('Periods on the map').select_option('history')
            expect(page.locator('[data-trade="santa-fe"]')).to_contain_text('future')
            page.get_by_role('button',name='Fit route overview').click()
            page.wait_for_function('!window.atlas.map.isMoving()')
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["trade-route-lines"]}).some(f=>f.properties.status==="future")')
            if name=='mobile':page.get_by_role('button',name='Hide controls',exact=True).click()
            page.screenshot(path=str(OUT/f'trade-history-overview-{name}.png'))
            if name=='mobile':page.get_by_role('button',name='Show controls',exact=True).click()
            page.get_by_label('Find a route, place or goods').fill('Santa Fe')
            page.locator('#trade-explorer>details>summary').click();expect(page.locator('#trade-list button')).to_have_count(1)
            page.locator('#trade-list button').click();expect(page.locator('#year-input')).to_have_value('1,821 CE')
            expect(page.locator('#details')).to_contain_text('Mountain')
            page.get_by_role('button',name='Close trade route details').click()
            if name=='mobile':page.get_by_role('button',name='Hide controls',exact=True).click()
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["trade-route-lines"]}).length>0')
            point=page.evaluate('''()=>{const map=window.atlas.map,top=document.querySelector('.timeline').getBoundingClientRect().top;for(let y=160;y<top-10;y+=2)for(let x=innerWidth>650?340:185;x<innerWidth-(innerWidth>650?340:40);x+=2)if(map.queryRenderedFeatures([x,y],{layers:['trade-route-lines']}).length)return{x,y};return null;}''')
            assert point;page.mouse.click(**point);expect(page.locator('#details h2')).to_contain_text('Santa Fe')
            page.screenshot(path=str(OUT/f'trade-routes-{name}.png'))
            # Known long closure and precise opening remain distinct from a broad era envelope.
            page.goto(URL+'/#y=1970&l=trade&route=suez',wait_until='networkidle')
            page.wait_for_function('window.atlas.map.isSourceLoaded("trade-routes")')
            assert not page.evaluate('window.atlas.map.querySourceFeatures("trade-routes").some(f=>f.properties.route==="suez")')
            page.goto(URL+'/#date=1914-08-14%20CE&l=trade&route=panama',wait_until='networkidle')
            expect(page.locator('#date-input')).to_have_value('1914-08-14 CE')
            assert not page.evaluate('window.atlas.map.querySourceFeatures("trade-routes").length')
            page.get_by_role('button',name='Next day',exact=True).click()
            page.wait_for_function('window.atlas.map.querySourceFeatures("trade-routes").some(f=>f.properties.route==="panama")')
            page.reload(wait_until='networkidle');expect(page.locator('#date-input')).to_have_value('1914-08-15 CE')
            # Paper has an explicitly curated Silk Roads hypothesis, not a generic network join.
            page.goto(URL+'/#y=800&t=paper&l=technology&tc=model',wait_until='networkidle')
            if page.locator('#map-controls').is_hidden():page.get_by_role('button',name='Show controls',exact=True).click()
            page.locator('#technology-regional-controls>details').filter(has=page.locator('#technology-reach-list')).locator('summary').click()
            page.locator('[data-reach="trade:silk-tianshan:paper-china-report"]').click()
            expect(page.locator('#details')).to_contain_text('not a dated spread front')
            assert page.locator('#details a[href*="whc.unesco.org"]').count()==1
            page.get_by_role('button',name='Explore this trade route’s history').click()
            expect(page.locator('#details h2')).to_contain_text('Tianshan')
            assert not errors,errors
        except Exception:
            page.screenshot(path=str(OUT/f'trade-routes-{name}-failure.png'));raise
        finally:context.close()
    browser.close()
print('Trade-route history, searches, type/time filters, route clicks, canal dates/closures, links and Silk Roads technology provenance passed on desktop/mobile.')
