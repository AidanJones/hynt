"""Historical policy scope and learner evidence before national benchmarks."""
from harness import URL, expect, finish, launch, open_context_page, shot, sync_playwright, wait_ready


def open_record(page, name):
    if page.locator('#map-controls').is_hidden():
        page.get_by_role('button', name='Show controls', exact=True).click()
    trail=page.locator('#technology-explorer details').filter(has=page.locator('#technology-trail'))
    if trail.get_attribute('open') is None:trail.locator('summary').click()
    page.locator('#technology-trail button').filter(has_text=name).click()
    page.wait_for_function('!window.atlas.map.isMoving() && window.atlas.map.loaded()')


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
            page.goto(URL+'/?school=writer#y=1834&t=writing&l=technology&tc=evidence&c=175.77,-37.77,5',wait_until='networkidle')
            wait_ready(page)
            expect(page.locator('[data-attestation="writing-tamihana-letters-1835"]')).to_have_count(0)
            page.get_by_role('button',name='Next year',exact=True).click()
            expect(page.locator('[data-attestation="writing-tamihana-letters-1835"]')).to_have_count(1)
            open_record(page,'Tamihana writing letters')
            expect(page.locator('#details')).to_contain_text('neither arithmetic nor the beginning of Maori knowledge')
            expect(page.locator('#details a[href*="1t82"]')).to_have_count(1)
            for place,before,record,title,source in [
                ('otaki','1858-01-07','mathematics-otaki-teaching-1858','Arithmetic at Otaki - teacher testimony 1858','AJHR1858'),
                ('maketu','1867-01-27','mathematics-maketu-teaching-1867','Arithmetic at Maketu - teacher report 1867','AJHR1867'),
                ('assessment','1867-06-02','mathematics-otaki-assessment-1867','Arithmetic at Otaki - contemporary inspection account 1867','AJHR1867')]:
                page.goto(URL+f'/?school={place}#date={before}%20CE&t=mathematics&cap=mathematics-calculation&l=technology&tc=model&c=175,-39,4',wait_until='networkidle')
                wait_ready(page)
                expect(page.locator(f'[data-attestation="{record}"]')).to_have_count(0)
                page.get_by_role('button',name='Next day',exact=True).click()
                expect(page.locator(f'[data-attestation="{record}"]')).to_have_count(1)
                open_record(page,title)
                expect(page.locator('#details')).to_contain_text('not a policy milestone')
                expect(page.locator('#details')).to_contain_text('no representative literacy rate')
                expect(page.locator(f'#details a[href*="{source}"]')).to_have_count(1)
                if place=='maketu':
                    expect(page.locator('#details')).to_contain_text('Maori-initiated school')
                    assert abs(page.evaluate('window.atlas.map.getCenter().lng')-176.45)<.1
                    shot(page,f'maketu-school-access-{name}.png')
                page.get_by_role('button',name='Close technology details',exact=True).click()
                if page.locator('#map-controls').is_hidden():
                    page.get_by_role('button',name='Show controls',exact=True).click()
                page.get_by_label('Show a component',exact=True).select_option('mathematics-geometry')
                expect(page.locator(f'[data-attestation="{record}"]')).to_have_count(0)
            # Direct links, panning through the date line and a copied view all
            # retain the requested local camera rather than clamping it west.
            page.goto(URL+'/?school=camera#y=1867&t=mathematics&l=technology&c=176.45,-37.76,4',wait_until='networkidle')
            wait_ready(page)
            assert abs(page.evaluate('window.atlas.map.getCenter().lng')-176.45)<.1
            page.evaluate('window.atlas.map.jumpTo({center:[181,-37.76],zoom:4})')
            page.wait_for_function('Math.abs(window.atlas.state.camera[0]+179)<.1')
            page.reload(wait_until='networkidle')
            wait_ready(page)
            assert abs(page.evaluate('window.atlas.map.getCenter().lng')+179)<.1
            page.goto(URL+'/?school=overview#y=1867&c=0,0,0.5',wait_until='networkidle')
            wait_ready(page)
            assert page.evaluate('window.atlas.map.getRenderWorldCopies()') == (size['width']<=512*2**.5)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            finish(page)
        except Exception:
            shot(page,f'institutional-history-{name}-failure.png')
            raise
        finally:context.close()
    browser.close()
print('French policy dates and Maori writer, teacher and inspection histories passed on desktop/mobile.')
