"""Follow individual species, inspect country reports and compare ceased production."""
import re
from harness import URL, expect, finish, launch, open_context_page, shot, sync_playwright, wait_ready


def hide_controls(page):
    if not page.locator('#map-controls').is_hidden():
        page.get_by_role('button', name='Hide controls', exact=True).click()


with sync_playwright() as p:
    browser = launch(p)
    for name, size in [('desktop', {'width': 1440, 'height': 1000}), ('mobile', {'width': 390, 'height': 844})]:
        context, page = open_context_page(browser, size, reduced_motion='reduce')
        try:
            page.goto(URL+'/?crop='+name+'#y=1570&t=farming&cap=farming-potatoes&l=technology&tc=model&c=-6,37,4', wait_until='networkidle')
            wait_ready(page)
            expect(page.locator('#technology-capability')).to_have_value('farming-potatoes')
            expect(page.locator('#technology-capability optgroup[label="Crops and plant evidence"]')).to_have_count(1)
            expect(page.locator('[data-attestation="farming-potato-spain"]')).to_have_count(1)
            expect(page.locator('[data-attestation="farming-chickens-ban-non-wat"]')).to_have_count(0)
            expect(page.locator('[data-attestation="farming-potato-china"]')).to_have_count(0)
            # Dedicated species buttons retain their component and start at its first evidence.
            page.locator('#technology-explorer').evaluate('(e)=>e.open=true')
            page.get_by_role('button', name='Chickens', exact=True).click()
            assert page.evaluate('window.atlas.state.technologyCapability') == 'farming-chickens'
            expect(page.locator('[data-attestation="farming-chickens-ban-non-wat"]')).to_have_count(1)
            expect(page.locator('[data-attestation="farming-goats-ganj-dareh"]')).to_have_count(0)
            # A positive national report colours a country index, not every farm.
            page.goto(URL+'/?snapshot='+name+'#y=2024&t=farming&cap=farming-potatoes&tm=active&l=technology&tc=model&c=78,22,3', wait_until='networkidle')
            wait_ready(page)
            hide_controls(page)
            has_india='''() => {const m=window.atlas.map;return m.queryRenderedFeatures(m.project([78,22]),{layers:['technology-region-fill']}).some(f=>f.properties.status==='regional');}'''
            page.wait_for_function(has_india)
            # Pan the target into the uncovered map area above the phone timeline.
            page.evaluate('''()=>{const m=window.atlas.map,p=m.project([78,22]);
              const bottom=document.querySelector('.map-caption').getBoundingClientRect().top;
              if(p.y>bottom-20)m.panBy([0,p.y-(150+bottom)/2],{duration:0});}''')
            page.wait_for_function('!window.atlas.map.isMoving()')
            point=page.evaluate('''()=>{const p=window.atlas.map.project([78,22]);return{x:p.x,y:p.y}}''')
            page.mouse.click(**point)
            expect(page.locator('#details')).to_contain_text('India - annual reports')
            expect(page.locator('#details')).to_contain_text('National presence, not a farm or factory map')
            expect(page.locator('#details a[href*="potato-production"]')).to_have_count(1)
            shot(page, 'potato-production-'+name+'.png')
            page.get_by_role('button', name='Close regional technology details', exact=True).click()
            page.get_by_role('button', name='Next year', exact=True).click()
            page.wait_for_function('!('+has_india+')()')
            page.get_by_role('button', name='Latest documented activity · 2024', exact=True).click()
            assert page.evaluate('window.atlas.state.year') == 2024
            page.reload(wait_until='networkidle')
            wait_ready(page)
            assert page.evaluate('window.atlas.state.technologyMode') == 'active'
            assert page.evaluate('window.atlas.state.technologyCapability') == 'farming-potatoes'
            # A local, process-specific closure keeps an inspectable grey marker.
            page.goto(URL+'/?closure='+name+'#date=2024-09-30%20CE&t=iron&cap=iron-blast-furnace&tm=active&l=technology&tc=model&c=-3.76,51.57,5', wait_until='networkidle')
            wait_ready(page)
            hide_controls(page)
            facility=page.locator('[data-attestation="iron-port-talbot-legacy"]')
            expect(facility).to_have_count(1)
            expect(facility).not_to_have_class(re.compile(r'\bformer-activity\b'))
            page.get_by_role('button', name='Next day', exact=True).click()
            expect(facility).to_have_class(re.compile(r'\bformer-activity\b'))
            page.evaluate('''()=>{const m=window.atlas.map,p=m.project([-3.76,51.57]);const bottom=document.querySelector('.map-caption').getBoundingClientRect().top;if(p.y>bottom-25)m.panBy([0,p.y-(150+bottom)/2],{duration:0});}''')
            page.wait_for_function('!window.atlas.map.isMoving()')
            facility.click()
            expect(page.locator('#details')).to_contain_text('Outside the documented activity interval')
            expect(page.locator('#details')).to_contain_text('the UK stopped producing steel')
            expect(page.locator('#details a[href*="22099"]')).to_have_count(1)
            assert page.evaluate('''()=>{const panel=document.querySelector('#details'),
              p=document.querySelector('[data-attestation="iron-port-talbot-legacy"]').getBoundingClientRect(),
              r=panel.getBoundingClientRect(),x=p.x+p.width/2,y=p.y+p.height/2;
              return x<r.left||x>r.right||y<r.top||y>r.bottom||panel.contains(document.elementFromPoint(x,y));}''')
            shot(page, 'steel-cessation-'+name+'.png')
            page.get_by_role('button', name='Close technology details', exact=True).click()
            page.goto(URL+'/?steel-country='+name+'#y=2025&t=iron&cap=iron-steelmaking&tm=active&l=technology&tc=model&c=-3.76,51.57,4', wait_until='networkidle')
            wait_ready(page)
            hide_controls(page)
            page.wait_for_function('''()=>{const m=window.atlas.map;return m.queryRenderedFeatures(m.project([-2,53]),{layers:['technology-region-fill']}).some(f=>f.properties.status==='regional');}''')
            expect(page.locator('[data-attestation="iron-port-talbot-legacy"]')).to_have_class(re.compile(r'\bformer-activity\b'))
            # A country/region list selection must also wrap near New Zealand
            # when starting from the single-world overview.
            page.goto(URL+'/?country-camera='+name+'#y=2024&t=farming&cap=farming-potatoes&tm=active&l=technology&tc=model&c=0,0,1', wait_until='networkidle')
            wait_ready(page)
            if page.locator('#map-controls').is_hidden():
                page.get_by_role('button', name='Show controls', exact=True).click()
            page.locator('#technology-explorer').evaluate('(e)=>e.open=true')
            page.locator('#technology-cell-research').evaluate('(e)=>e.open=true')
            page.locator('#technology-area').fill('6d39')
            page.locator('[data-cell="s2:6:6d39"]').click()
            page.wait_for_function('!window.atlas.map.isMoving()')
            assert 172 < page.evaluate('window.atlas.map.getCenter().lng') < 176
            page.get_by_role('button', name='Close regional technology details', exact=True).click()
            page.get_by_label('Follow a technology package', exact=True).select_option('mathematics')
            assert page.evaluate('window.atlas.state.technologyMode') == 'active'
            # A modern-availability action remains reachable when this package
            # has no production intervals, and explains the change of view.
            page.get_by_role('button', name='Modern coverage · 2026', exact=True).click()
            assert page.evaluate('window.atlas.state.technologyMode') == 'cumulative'
            assert page.evaluate('window.atlas.state.year') == 2026
            page.wait_for_function('''()=>{const m=window.atlas.map;return m.queryRenderedFeatures(m.project([10,10]),{layers:['technology-region-fill']}).some(f=>f.properties.status==='regional');}''')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            finish(page)
        except Exception:
            shot(page, 'crop-activity-failure-'+name+'.png')
            raise
        finally:
            context.close()
    browser.close()
print('Species journeys, country activity snapshots, expiry and process-specific closure passed on desktop/mobile.')
