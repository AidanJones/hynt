"""Default inferred areas, actual map clicks, evidence drill-down and route limits."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
URL=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8001'
OUT=Path(__file__).resolve().parents[1]/'test-results';OUT.mkdir(exist_ok=True)

def map_point(page,layer,field,value):
    return page.evaluate('''([layer,field,value])=>{const m=window.atlas.map,b=document.querySelector('.timeline').getBoundingClientRect();for(let y=155;y<b.top-15;y+=3)for(let x=innerWidth>650?335:190;x<innerWidth-(innerWidth>650?340:45);x+=3){const f=m.queryRenderedFeatures([x,y],{layers:[layer]});if(f.some(f=>f.properties[field]===value)&&!document.elementFromPoint(x,y)?.closest('button,input,aside,.timeline'))return{x,y};}return null;}''',[layer,field,value])

with sync_playwright() as p:
    browser=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'] if sys.platform=='win32' else ['--enable-unsafe-swiftshader'])
    for name,size in [('desktop',{'width':1440,'height':1000}),('mobile',{'width':390,'height':844})]:
        context=browser.new_context(viewport=size,reduced_motion='reduce');page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        try:
            page.goto(URL,wait_until='networkidle');page.wait_for_function('window.atlas?.map.loaded()',timeout=60000)
            expect(page.locator('#technology-package')).to_have_value('writing');expect(page.locator('#technology-coverage')).to_have_value('model')
            page.wait_for_function('document.querySelector("#technology-region-count").textContent.includes("possible-reach footprints")')
            if name=='mobile':page.get_by_role('button',name='Hide controls',exact=True).click()
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).some(f=>f.properties.status==="inferred")')
            point=map_point(page,'technology-region-fill','status','inferred');assert point,'An inferred map area should be clickable'
            page.mouse.click(**point)
            expect(page.locator('#details')).to_contain_text('Optional polity assumption')
            expect(page.locator('#details')).to_contain_text('Seed:')
            page.get_by_role('button',name='Read the seed evidence & sources').first.click()
            expect(page.locator('#details')).to_contain_text('Sources & evidence')
            page.get_by_role('button',name='Close technology details').click()
            # Intellectual endpoints do not create a route corridor.
            page.goto(URL+'/#y=1145&t=algebra&l=technology&tc=model',wait_until='networkidle')
            page.wait_for_function('window.atlas.map.isSourceLoaded("technology-reach")')
            assert not page.evaluate('window.atlas.map.querySourceFeatures("technology-reach").some(f=>f.properties.basis==="transmission corridor scenario")')
            # Documented relocation permits a visibly hypothetical corridor after arrival.
            page.goto(URL+'/#y=1475&t=printing&l=technology&tc=model&c=1.5,51.3,4.8',wait_until='networkidle')
            page.wait_for_function('document.querySelector("#technology-region-count").textContent.includes("possible-reach footprints")')
            assert not page.evaluate('window.atlas.map.querySourceFeatures("technology-reach").some(f=>f.properties.basis==="transmission corridor scenario")')
            page.goto(URL+'/#y=1476&t=printing&l=technology&tc=model&c=1.5,51.3,4.8',wait_until='networkidle')
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-reach-fill"]}).some(f=>f.properties.basis==="transmission corridor scenario")')
            if name=='mobile' and not page.locator('#map-controls').is_hidden():page.get_by_role('button',name='Hide controls',exact=True).click()
            point=map_point(page,'technology-reach-fill','basis','transmission corridor scenario');assert point
            page.mouse.click(**point)
            # Overlapping local hypotheses may also be selected; corridor remains browsable.
            if 'Possible transmission corridor' not in page.locator('#details').inner_text():
                page.locator('#details .close').click()
                if page.locator('#map-controls').is_hidden():page.get_by_role('button',name='Show controls',exact=True).click()
                page.locator('#technology-reach-list').locator('..').locator('summary').click()
                page.locator('[data-reach="corridor:caxton-move"]').click()
            expect(page.locator('#details')).to_contain_text('actual itinerary and stops are unknown')
            expect(page.locator('#details')).to_contain_text('Bruges')
            expect(page.locator('#details')).to_contain_text('Westminster')
            assert page.locator('#details a[href*="merton.ox.ac.uk"]').count()==1
            page.screenshot(path=str(OUT/f'inferred-reach-{name}.png'))
            page.get_by_role('button',name='Read evidence: Caxton printing in Bruges').click()
            expect(page.locator('#details h2')).to_contain_text('Caxton printing in Bruges')
            assert page.locator('#details a[href*="merton.ox.ac.uk"]').count()==1
            page.get_by_role('button',name='Close technology details').click()
            if page.locator('#map-controls').is_hidden():page.get_by_role('button',name='Show controls',exact=True).click()
            page.get_by_label('Regional coverage').select_option('evidence')
            page.wait_for_function('window.atlas.map.querySourceFeatures("technology-reach").length===0')
            page.reload(wait_until='networkidle');expect(page.locator('#technology-coverage')).to_have_value('evidence')
            assert not errors,errors
        except Exception:
            page.screenshot(path=str(OUT/f'inferred-reach-{name}-failure.png'));raise
        finally:context.close()
    browser.close()
print('Default inferred coverage, map-to-source drill-down, optional evidence-only view and explicitly hypothetical route footprints passed on desktop/mobile.')
