"""Record throttled desktop observations; this does not certify a physical phone."""
import json
import time

from harness import OUT, ROOT, URL, finish, launch, open_context_page, sync_playwright

records = []
with sync_playwright() as p:
    browser = launch(p)
    for label, bits, latency, viewport in [('broadband-desktop', 10_000_000, 40, {'width': 1440, 'height': 1000}), ('slower-phone-viewport', 1_600_000, 150, {'width': 390, 'height': 844})]:
        context, page = open_context_page(browser, viewport)
        cdp = context.new_cdp_session(page)
        cdp.send('Network.enable')
        cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': latency, 'downloadThroughput': bits / 8, 'uploadThroughput': bits / 8})
        start = time.perf_counter()
        page.goto(URL, wait_until='domcontentloaded')
        page.wait_for_function('window.atlas?.features.length>0&&window.atlas.map.queryRenderedFeatures({layers:["polity-fill"]}).length>0', timeout=120000)
        first = time.perf_counter() - start
        page.wait_for_load_state('networkidle')
        renderer = page.evaluate('''()=>{const gl=window.atlas.map.getCanvas().getContext('webgl2'),e=gl.getExtension('WEBGL_debug_renderer_info');return e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)}''')
        bodies = page.evaluate('performance.getEntriesByType("resource").reduce((n,r)=>n+r.encodedBodySize,0)')
        records.append({'case': label, 'bits_per_second': bits, 'latency_ms': latency, 'viewport': viewport, 'first_rendered_polity_seconds': round(first, 3), 'resource_body_bytes': bodies, 'renderer': renderer, 'browser': browser.version, 'physical_phone': False})
        finish(page)
        context.close()
    browser.close()
result = {'observations': records, 'limits': 'CDP network throttling on this desktop, cold browser contexts. Small viewport is not a physical phone; local HTTP server and configured latency are not a field network. First render requires visible polity geometry.'}
OUT.mkdir(exist_ok=True)
(OUT / 'network-performance.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, indent=2))
