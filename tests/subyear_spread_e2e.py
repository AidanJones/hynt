"""Daily and sparse-cell user journeys on the real static viewer."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
URL=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8001'
OUT=Path(__file__).resolve().parents[1]/'test-results';OUT.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'] if sys.platform=='win32' else ['--enable-unsafe-swiftshader'])
    for label,size in [('desktop',{'width':1440,'height':1000}),('mobile',{'width':390,'height':844})]:
        context=browser.new_context(viewport=size,reduced_motion='reduce');context.tracing.start(screenshots=True,snapshots=True)
        page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        try:
            page.goto(URL+'/#y=1066&l=events',wait_until='networkidle');page.wait_for_function('window.atlas?.map.loaded()',timeout=60000)
            page.get_by_label('Time detail').select_option('day')
            page.get_by_label('Calendar',exact=True).select_option('julian')
            page.get_by_label('Date · YYYY-MM-DD BCE/CE').fill('1066-10-13 CE');page.locator('#date-input').press('Enter')
            expect(page.locator('[data-event="hastings"]')).to_have_count(0)
            page.get_by_role('button',name='Next day',exact=True).click()
            expect(page.locator('#date-input')).to_have_value('1066-10-14 CE')
            expect(page.locator('[data-event="hastings"]')).to_have_count(1)
            page.reload(wait_until='networkidle');expect(page.locator('#date-calendar')).to_have_value('julian')
            expect(page.locator('#date-input')).to_have_value('1066-10-14 CE')
            page.get_by_role('button',name='Previous day',exact=True).click()
            expect(page.locator('[data-event="hastings"]')).to_have_count(0)
            # Changing calendar preserves the instant, not the source date spelling.
            page.get_by_label('Calendar',exact=True).select_option('gregorian')
            expect(page.locator('#date-input')).to_have_value('1066-10-19 CE')
            page.goto(URL+'/#date=0001-12-31%20BCE&l=technology&t=writing',wait_until='networkidle')
            page.get_by_role('button',name='Next day',exact=True).click()
            expect(page.locator('#date-input')).to_have_value('0001-01-01 CE')
            # Source precision remains a year window on a daily technology view.
            page.goto(URL+'/#date=0105-06-01%20CE&l=technology&t=paper&c=80,30,1.8',wait_until='networkidle')
            page.wait_for_function('window.atlas?.map.loaded()')
            expect(page.locator('[data-attestation="paper-china-report"]')).to_have_count(1)
            if not page.get_by_label('Follow a technology package').is_visible():page.locator('#technology-explorer>summary').click()
            if not page.locator('#technology-trail').is_visible():
                page.locator('.technology-journey>summary').click()
            page.locator('#technology-trail button').first.click()
            expect(page.locator('#details')).to_contain_text('Source date precision: year')
            page.get_by_role('button',name='Close technology details').click()
            page.get_by_label('Time detail').select_option('day')
            page.wait_for_function('document.querySelector("#technology-region-count").textContent.includes("evidence map cells")')
            page.get_by_role('button',name='Fit recorded places to map').click()
            page.wait_for_function('!window.atlas.map.isMoving()')
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).length>0')
            assert page.evaluate('window.atlas.map.querySourceFeatures("technology-regions").every(f=>String(f.id||f.properties.id).startsWith("s2:"))')
            if label=='desktop':
                measurement=page.evaluate('''async()=>{const frames=[];let last=performance.now();for(let i=0;i<120;i++){document.querySelector('#next').click();await new Promise(requestAnimationFrame);const now=performance.now();frames.push(now-last);last=now;}const sorted=[...frames].sort((a,b)=>a-b);return {updates:frames.length,mean_frame_ms:frames.reduce((a,b)=>a+b,0)/frames.length,p95_frame_ms:sorted[Math.floor(sorted.length*.95)],rendered_cells:window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).length,scope:"Desktop laboratory: 120 day updates with actual S2 coverage loaded; not physical-phone certification"}}''')
                assert measurement['rendered_cells']>0
                (OUT/'subyear-playback.json').write_text(json.dumps(measurement,indent=2),encoding='utf-8')
            if label=='mobile' and not page.locator('#map-controls').is_hidden():page.get_by_role('button',name='Hide controls',exact=True).click()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.screenshot(path=str(OUT/f'subyear-spread-{label}.png'))
            assert not errors,errors
        except Exception:
            page.screenshot(path=str(OUT/f'subyear-spread-{label}-failure.png'));raise
        finally:
            context.tracing.stop(path=str(OUT/f'subyear-spread-{label}.zip'));context.close()
    # A same-length corrupted package must fail its checksum and be retryable.
    context=browser.new_context();page=context.new_page()
    def corrupt(route):
        response=route.fetch();body=bytearray(response.body());body[-1]^=1
        route.fulfill(response=response,body=bytes(body))
    page.route('**/data/spread/writing.json.gz*',corrupt,times=1)
    page.goto(URL+'/#y=117&t=writing&l=technology',wait_until='networkidle')
    page.get_by_role('button',name='Retry regional evidence').wait_for(state='visible')
    expect(page.locator('[data-attestation="writing-uruk"]')).to_have_count(1)
    page.get_by_role('button',name='Retry regional evidence').click()
    expect(page.locator('#technology-region-count')).to_contain_text('evidence map cells')
    context.close();browser.close()
print('Daily Gregorian/Julian and BCE/CE navigation, source precision, S2 rendering, legacy annual links and sparse-shard recovery passed on desktop/mobile.')
