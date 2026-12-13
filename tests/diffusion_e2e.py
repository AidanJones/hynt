"""Exercise the general source-rooted model across every package and several dates."""
import gzip
import json

from harness import ROOT, URL, expect, finish, launch, open_context_page, shot, sync_playwright, wait_ready
from pipeline.temporal import civil_year


atlas=ROOT/'atlas'
index=json.loads((atlas/'data/technology-regions.json').read_text(encoding='utf-8'))
read=lambda ref:json.loads(gzip.decompress((atlas/ref['url']).read_bytes()))
cells=sorted(read(index['grid']['index']),key=lambda c:c['id'])
examples=[]
for package in index['packages']:
    claim=next(c for c in read(package)['claims'] if c['basis']=='connected spread scenario')
    cell,offset=claim['arrivals'][len(claim['arrivals'])//2]
    lon,lat=cells[cell]['anchor']
    examples.append((package['id'],claim['capabilities'][0],civil_year(claim['effective_from']+offset),lon,lat))

with sync_playwright() as p:
    browser=launch(p)
    for name,size in [('desktop',{'width':1440,'height':1000}),('mobile',{'width':390,'height':844})]:
        context,page=open_context_page(browser,size,reduced_motion='reduce')
        for package,cap,year,lon,lat in examples:
            page.goto(URL+f'/?diffusion={name}-{package}#y={year}&t={package}&cap={cap}&l=technology&tc=model&c={lon},{lat},5',wait_until='networkidle')
            wait_ready(page)
            if not page.locator('#map-controls').is_hidden():
                page.get_by_role('button',name='Hide controls',exact=True).click()
            page.wait_for_function('''([lon,lat])=>{const m=window.atlas.map;return m.queryRenderedFeatures(m.project([lon,lat]),{layers:['technology-region-fill']}).some(f=>f.properties.status!=='unknown');}''',arg=[lon,lat])
            page.evaluate('''([lon,lat])=>{const m=window.atlas.map,p=m.project([lon,lat]),bottom=document.querySelector('.map-caption').getBoundingClientRect().top;if(p.y>bottom-25)m.panBy([0,p.y-(150+bottom)/2],{duration:0});}''',[lon,lat])
            page.wait_for_function('!window.atlas.map.isMoving()')
            point=page.evaluate('''([lon,lat])=>{const p=window.atlas.map.project([lon,lat]);return{x:p.x,y:p.y}}''',[lon,lat])
            page.mouse.click(**point)
            expect(page.locator('#details')).to_contain_text('Evolving inferred access')
            expect(page.locator('#details')).to_contain_text('not measured historical speeds or probabilities')
            button=page.get_by_role('button',name='Read the source evidence & citations',exact=False).first
            button.scroll_into_view_if_needed()
            shot(page,f'diffusion-{package}-{name}.png')
            button.click()
            expect(page.get_by_role('button',name='Close technology details',exact=True)).to_be_visible()
            expect(page.locator('#details a[href^="https://"]').first).to_be_visible()
            assert page.evaluate('window.atlas.state.technologyCapability')==cap
            finish(page)
        context.close()
    browser.close()
