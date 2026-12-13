"""Default inferred areas, actual map clicks, evidence drill-down and route limits."""
from harness import (URL, expect, finish, launch, open_context_page, shot, sync_playwright,
                     wait_ready)


def map_point(page, layer, field, value):
    """Find a screen point where the given map layer is clickable."""
    return page.evaluate('''([layer,field,value])=>{const m=window.atlas.map,b=document.querySelector('.timeline').getBoundingClientRect();for(let y=155;y<b.top-15;y+=3)for(let x=innerWidth>650?335:190;x<innerWidth-(innerWidth>650?340:45);x+=3){const f=m.queryRenderedFeatures([x,y],{layers:[layer]});if(f.some(f=>f.properties[field]===value)&&!document.elementFromPoint(x,y)?.closest('button,input,aside,.timeline,.map-caption'))return{x,y};}return null;}''', [layer, field, value])


with sync_playwright() as p:
    browser = launch(p)
    for name, size in [('desktop', {'width': 1440, 'height': 1000}), ('mobile', {'width': 390, 'height': 844})]:
        context, page = open_context_page(browser, size, reduced_motion='reduce')
        try:
            page.goto(URL, wait_until='networkidle')
            wait_ready(page)
            expect(page.locator('#technology-package')).to_have_value('writing')
            expect(page.locator('#technology-coverage')).to_have_value('model')
            page.wait_for_function('document.querySelector("#technology-region-count").textContent.includes("possible-reach footprints")')
            if name == 'mobile':
                page.get_by_role('button', name='Hide controls', exact=True).click()
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).some(f=>f.properties.status==="inferred")')
            point = map_point(page, 'technology-region-fill', 'status', 'inferred')
            assert point, 'An inferred map area should be clickable'
            page.mouse.click(**point)
            page.wait_for_function('''()=>{const p=document.querySelector('#details');return !p.hidden&&(p.textContent.includes('Evolving inferred access')||p.textContent.includes('Optional polity assumption'));}''')
            # The default map now includes evolving source-rooted access as well
            # as polity assumptions; both must drill down into real evidence.
            if 'Evolving inferred access' in page.locator('#details').text_content():
                expect(page.locator('#details')).to_contain_text('not measured historical speeds or probabilities')
                seed = page.get_by_role('button', name='Read the source evidence & citations')
            else:
                expect(page.locator('#details')).to_contain_text('Optional polity assumption')
                expect(page.locator('#details')).to_contain_text('Seed:')
                seed = page.get_by_role('button', name='Read the seed evidence & sources')
            assert seed.count() >= 1, 'the inferred area names no seed evidence'
            seed.nth(0).click()
            expect(page.locator('#details')).to_contain_text('Sources & evidence')
            page.get_by_role('button', name='Close technology details').click()
            # Keep a separate strict check of the original polity-only mode.
            page.goto(URL+f'/?polity-check={name}#y=117&t=writing&l=technology&tc=polity&c=-2,52,4.8',wait_until='networkidle')
            wait_ready(page)
            if name=='mobile' and not page.locator('#map-controls').is_hidden():
                page.get_by_role('button',name='Hide controls',exact=True).click()
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).some(f=>f.properties.status==="inferred")')
            point=map_point(page,'technology-region-fill','status','inferred')
            assert point,'A polity-only area should remain clickable'
            page.mouse.click(**point)
            expect(page.locator('#details')).to_contain_text('Optional polity assumption')
            expect(page.locator('#details')).to_contain_text('Seed:')
            expect(page.locator('#details')).not_to_contain_text('Evolving inferred access')
            page.get_by_role('button',name='Read the seed evidence & sources').first.click()
            expect(page.locator('#details')).to_contain_text('Sources & evidence')
            page.get_by_role('button',name='Close technology details').click()
            # Intellectual endpoints do not create a route corridor.
            page.goto(URL + f'/?route-check={name}-1145#y=1145&t=algebra&l=technology&tc=model', wait_until='networkidle')
            wait_ready(page)
            page.wait_for_function('window.atlas.map.getSource("technology-reach")&&window.atlas.map.isSourceLoaded("technology-reach")')
            assert not page.evaluate('window.atlas.map.querySourceFeatures("technology-reach").some(f=>f.properties.basis==="transmission corridor scenario")')
            # Documented relocation permits a visibly hypothetical corridor after arrival.
            page.goto(URL + f'/?route-check={name}-1475#y=1475&t=printing&l=technology&tc=model&c=1.5,50.3,4.8', wait_until='networkidle')
            wait_ready(page)
            page.wait_for_function('document.querySelector("#technology-region-count").textContent.includes("possible-reach footprints")')
            assert not page.evaluate('window.atlas.map.querySourceFeatures("technology-reach").some(f=>f.properties.basis==="transmission corridor scenario")')
            page.goto(URL + f'/?route-check={name}-1476#y=1476&t=printing&l=technology&tc=model&c=1.5,50.3,4.8', wait_until='networkidle')
            wait_ready(page)
            page.wait_for_function('window.atlas.map.getLayer("technology-reach-fill")&&window.atlas.map.queryRenderedFeatures({layers:["technology-reach-fill"]}).some(f=>f.properties.basis==="transmission corridor scenario")')
            if name == 'mobile' and not page.locator('#map-controls').is_hidden():
                page.get_by_role('button', name='Hide controls', exact=True).click()
            point = map_point(page, 'technology-reach-fill', 'basis', 'transmission corridor scenario')
            assert point, 'The corridor footprint must be clickable'
            page.mouse.click(**point)
            page.wait_for_function('!document.querySelector("#details").hidden')
            # The map click may land on an overlapping local hypothesis. The
            # open panel covers the controls on a narrow viewport, so it is
            # closed and the corridor is then selected by name.
            page.locator('#details .close').click()
            if page.locator('#map-controls').is_hidden():
                page.get_by_role('button', name='Show controls', exact=True).click()
            reach = page.locator('#technology-regional-controls>details').filter(
                has=page.locator('#technology-reach-list'))
            if reach.get_attribute('open') is None:
                reach.locator('summary').click()
            page.locator('[data-reach="corridor:caxton-move"]').click()
            expect(page.locator('#details')).to_contain_text('Possible transmission corridor')
            expect(page.locator('#details')).to_contain_text('actual itinerary and stops are unknown')
            expect(page.locator('#details')).to_contain_text('Bruges')
            expect(page.locator('#details')).to_contain_text('Westminster')
            assert page.locator('#details a[href*="merton.ox.ac.uk"]').count() == 1
            shot(page, f'inferred-reach-{name}.png')
            page.get_by_role('button', name='Read evidence: Caxton printing in Bruges').click()
            expect(page.locator('#details h2')).to_contain_text('Caxton printing in Bruges')
            assert page.locator('#details a[href*="merton.ox.ac.uk"]').count() == 1
            page.get_by_role('button', name='Close technology details').click()
            if page.locator('#map-controls').is_hidden():
                page.get_by_role('button', name='Show controls', exact=True).click()
            page.get_by_label('Regional coverage').select_option('evidence')
            page.wait_for_function('window.atlas.map.querySourceFeatures("technology-reach").length===0')
            page.reload(wait_until='networkidle')
            expect(page.locator('#technology-coverage')).to_have_value('evidence')
            finish(page)
        except Exception:
            shot(page, f'inferred-reach-{name}-failure.png')
            raise
        finally:
            context.close()
    browser.close()
print('Default inferred coverage, map-to-source drill-down, optional evidence-only view and explicitly hypothetical route footprints passed on desktop/mobile.')
