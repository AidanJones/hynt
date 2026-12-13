"""Inspect historical regional availability, its sources and separate activity mode."""
from harness import URL, expect, finish, launch, open_context_page, shot, sync_playwright, wait_ready


with sync_playwright() as p:
    browser = launch(p)
    for name, size in [('desktop', {'width': 1440, 'height': 1000}), ('mobile', {'width': 390, 'height': 844})]:
        context, page = open_context_page(browser, size, reduced_motion='reduce')
        for year, cap, lon, lat, label, source in [
            (1746, 'potatoes', -4, 40, 'Mainland Spain cultivation and exchange network', 'wrap.warwick.ac.uk/id/eprint/89714/'),
            (1746, 'potatoes', 117.8, 27, 'Southeast Chinese coastal cultivation and exchange network', 'cas.scu.edu.cn/info/1073/1661.htm'),
            (1746, 'potatoes', 13, 52.5, 'German-speaking central European garden networks', 'wrap.warwick.ac.uk/id/eprint/89714/'),
            (1746, 'potatoes', -74, -12, 'Peruvian and Bolivian Andean cultivated region', 'Cambridge-World-History-Of-Food-IIB3-Potatoes-White.pdf'),
            (1700, 'potatoes', -8, 53, 'Ireland — likely regional availability', 'irishpotatofederation.ie'),
            (1775, 'potatoes', -4.5, 57.2, 'Highland Scotland — likely regional availability', 'Potato_QJE_web_appendix.pdf'),
            (1800, 'potatoes', 102, 26, 'Southwest China — likely regional availability', 'Potato_QJE_web_appendix.pdf'),
            (-300, 'chickens', -1.5, 51.5, 'Southern Britain — likely regional availability', '10.15184/aqy.2021.90'),
        ]:
            page.goto(URL+f'/?history={name}-{cap}-{year}-{lon}#y={year}&t=farming&cap=farming-{cap}&l=technology&tc=model&c={lon},{lat},5', wait_until='networkidle')
            wait_ready(page)
            if not page.locator('#map-controls').is_hidden():
                page.get_by_role('button', name='Hide controls', exact=True).click()
            page.wait_for_function('''([lon,lat])=>{const m=window.atlas.map;return m.queryRenderedFeatures(m.project([lon,lat]),{layers:['technology-region-fill']}).some(f=>f.properties.status==='regional');}''', arg=[lon,lat])
            page.evaluate('''([lon,lat])=>{const m=window.atlas.map,p=m.project([lon,lat]),bottom=document.querySelector('.map-caption').getBoundingClientRect().top;if(p.y>bottom-25)m.panBy([0,p.y-(150+bottom)/2],{duration:0});}''', [lon,lat])
            page.wait_for_function('!window.atlas.map.isMoving()')
            point=page.evaluate('''([lon,lat])=>{const p=window.atlas.map.project([lon,lat]);return{x:p.x,y:p.y}}''', [lon,lat])
            page.mouse.click(**point)
            expect(page.locator('#details')).to_contain_text(label)
            expect(page.locator('#details')).to_contain_text('Regional availability assumption')
            expect(page.locator('#details')).to_contain_text('not a source-published boundary')
            expect(page.locator(f'#details a[href*="{source}"]')).to_have_count(1)
            shot(page,f'historical-{cap}-{year}-{lon}-{name}.png')
            finish(page)
        context.close()
    browser.close()
