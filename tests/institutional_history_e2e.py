"""Historical policy scope and learner evidence before national benchmarks."""
from harness import URL, expect, finish, launch, open_context_page, shot, sync_playwright, wait_ready


with sync_playwright() as p:
    browser=launch(p)
    for name,size in [('desktop',{'width':1440,'height':1000}),('mobile',{'width':390,'height':844})]:
        context,page=open_context_page(browser,size,reduced_motion='reduce')
        try:
            for package,date,cap in [('writing','1882-03-27','writing-recording'),('mathematics','1882-07-26','mathematics-geometry')]:
                page.goto(URL+f'/?school={package}#date={date}%20CE&t={package}&cap={cap}&l=technology&tc=evidence&c=5,42,5',wait_until='networkidle')
                wait_ready(page)
                page.wait_for_function('document.querySelector("#technology-region-count").textContent.includes("evidence map cells")')
                if name=='mobile' and not page.locator('#map-controls').is_hidden():
                    page.get_by_role('button',name='Hide controls',exact=True).click()
                assert not page.evaluate('''()=>{const m=window.atlas.map;return m.queryRenderedFeatures(m.project([4.85,45.76]),{layers:['technology-region-fill']}).some(f=>f.properties.status==='regional');}''')
                page.get_by_role('button',name='Next day',exact=True).click()
                page.wait_for_function('''()=>{const m=window.atlas.map;return m.queryRenderedFeatures(m.project([4.85,45.76]),{layers:['technology-region-fill']}).some(f=>f.properties.status==='regional');}''')
                point=page.evaluate('''()=>{const p=window.atlas.map.project([4.85,45.76]);return{x:p.x,y:p.y};}''')
                page.mouse.click(**point)
                expect(page.locator('#details')).to_contain_text('Metropolitan France, 1882 borders')
                expect(page.locator('#details')).to_contain_text('excludes Alsace-Lorraine')
                expect(page.locator('#details')).to_contain_text('insufficient school premises')
                expect(page.locator('#details a[href*="education.gouv.fr"]')).to_have_count(1)
                shot(page,f'france-school-{package}-{name}.png')
                page.get_by_role('button',name='Close regional technology details').click()
            page.goto(URL+'/?school=maori#y=1815&t=writing&l=technology&tc=model&c=174,-36,4',wait_until='networkidle')
            wait_ready(page)
            expect(page.locator('[data-attestation="writing-rangihoua-school"]')).to_have_count(0)
            page.get_by_role('button',name='Next year',exact=True).click()
            expect(page.locator('[data-attestation="writing-rangihoua-school"]')).to_have_count(1)
            expect(page.locator('[data-attestation="writing-rangitawhiro-copybook"]')).to_have_count(0)
            page.locator('#year-input').fill('1829')
            page.locator('#year-input').press('Enter')
            expect(page.locator('[data-attestation="writing-rangitawhiro-copybook"]')).to_have_count(1)
            if page.locator('#map-controls').is_hidden():
                page.get_by_role('button',name='Show controls',exact=True).click()
            trail=page.locator('#technology-explorer details').filter(has=page.locator('#technology-trail'))
            if trail.get_attribute('open') is None:trail.locator('summary').click()
            page.locator('#technology-trail button').filter(has_text='Rangitawhiro').click()
            expect(page.locator('#details')).to_contain_text('well before the 1878 policy benchmark')
            expect(page.locator('#details')).to_contain_text('not a surveyed school')
            expect(page.locator('#details a[href*="rangitawhiros-copy-book"]')).to_have_count(1)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            shot(page,f'maori-learner-{name}.png')
            finish(page)
        except Exception:
            shot(page,f'institutional-history-{name}-failure.png')
            raise
        finally:context.close()
    browser.close()
print('French document dates, policy caveats and early Maori teaching/learner evidence passed on desktop/mobile.')
