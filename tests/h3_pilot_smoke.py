"""Measure derived H3/S2 rendering, decoding and source clicks in the real atlas.

Payloads use local Playwright route fulfilment, not a production network/CDN.
Times are local decode/worker/render measurements, not internet latency.
"""
import argparse
import gzip
import json
import platform
import statistics
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

from shapely.geometry import shape

from harness import (OUT, ROOT, URL, finish, launch, open_context_page, shot,
                     sync_playwright, wait_ready)


def fixtures():
    report_path = ROOT / 'benchmarks/h3-connectivity-pilot.json'
    report = json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() else None
    directory = OUT / 'h3-pilot'
    if report is None or any(not (directory / row['payload']).exists() for row in report['rows']):
        report_path = OUT / 'h3-connectivity-pilot.json'
        subprocess.run([sys.executable, '-m', 'pipeline.h3_pilot', '--report', str(report_path)], cwd=ROOT, check=True)
        report = json.loads(report_path.read_text(encoding='utf-8'))
    return report, directory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', nargs='?', default=URL)
    parser.add_argument('--samples', type=int, choices=range(1, 6), default=3)
    parser.add_argument('--report', type=Path, default=ROOT / 'benchmarks/h3-browser-pilot.json')
    args = parser.parse_args()
    report, directory = fixtures()
    rows = [r for r in report['rows'] if not (r['system'] == 's2' and r['resolution'] == 7)]
    results = []
    with sync_playwright() as p:
        browser = launch(p)
        for viewport, size in [('desktop', {'width': 1440, 'height': 1000}), ('mobile', {'width': 390, 'height': 844})]:
            for case in ['wales', 'silk', 'atlantic']:
                context, page = open_context_page(browser, size, reduced_motion='reduce')
                try:
                    def serve(route):
                        filename = Path(urlsplit(route.request.url).path).name
                        if filename not in {r['payload'] for r in rows}:
                            route.abort()
                            return
                        route.fulfill(body=(directory / filename).read_bytes(), content_type='application/octet-stream',
                                      headers={'Cache-Control': 'no-store'})
                    page.route('**/__h3_pilot__/*.json.gz*', serve)
                    page.goto(args.url.rstrip('/') + '/?pilot=' + case + '#y=1771&l=', wait_until='networkidle')
                    wait_ready(page)
                    if not page.locator('#map-controls').is_hidden():
                        page.get_by_role('button', name='Hide controls', exact=True).click()
                    page.evaluate('''async()=>{
                      const {openPanel,element,link}=await import('/panel.js');
                      const map=window.atlas.map;
                      map.addSource('pilot-cells',{type:'geojson',data:{type:'FeatureCollection',features:[]}});
                      map.addLayer({id:'pilot-fill',type:'fill',source:'pilot-cells',paint:{'fill-color':['match',['get','system'],'h3','#52949a','#876a9b'],'fill-opacity':0.45}});
                      map.addLayer({id:'pilot-line',type:'line',source:'pilot-cells',paint:{'line-color':'#315e4f','line-width':0.6}});
                      map.on('click','pilot-fill',event=>{
                        const id=event.features[0]?.properties.id;if(!id)return;
                        window.__pilotClick=id;
                        const panel=openPanel({eyebrow:'EXPERIMENTAL CONNECTIVITY',title:id,closeLabel:'Close pilot details'});
                        panel.append(element('p','Experimental contact cell; not observed adoption'),element('p',window.__pilot.note));
                        panel.append(element('h3','Context references, not a find at this cell'));
                        for(const source of window.__pilot.sources)panel.append(link(source.title,source.url));
                        panel.append(element('h3','Original observations'));
                        for(const a of window.__pilot.evidence)panel.append(element('p',`${a.name} · ${a.date_label} · ${a.coordinates.join(', ')}`));
                      });
                    }''')
                    for row in [r for r in rows if r['case'] == case]:
                        print(f'{viewport} {case} {row["system"]}:{row["resolution"]}: measuring',flush=True)
                        raw = (directory / row['payload']).read_bytes()
                        payload = json.loads(gzip.decompress(raw))
                        page.evaluate('''bounds=>{window.atlas.map.fitBounds([[bounds[0],bounds[1]],[bounds[2],bounds[3]]],{padding:{left:20,right:20,top:140,bottom:document.querySelector('.timeline').offsetHeight+25},duration:0});}''', payload['bounds'])
                        page.wait_for_function('!window.atlas.map.isMoving()')
                        samples = []
                        for _ in range(args.samples):
                            samples.append(page.evaluate('''async part=>{
                              let stage='import',timer;
                              const operation=async()=>{
                              const {loadCompressed}=await import('/spread-store.js'),m=window.atlas.map;
                              stage='decode';
                              const started=performance.now();
                              const data=await loadCompressed(part);
                              stage='render';
                              window.__pilot=data;
                              const done=new Promise((resolve,reject)=>{
                                const timer=setTimeout(()=>reject(Error('Pilot render timed out; loaded='+m.loaded()+', tiles='+m.areTilesLoaded())),15000);
                                m.once('idle',()=>{clearTimeout(timer);resolve()});
                              });
                              m.getSource('pilot-cells').setData(data);
                              await done;
                              const load=performance.now()-started;
                              stage='frames';
                              const frames=[];let last=performance.now(),heap=performance.memory?.usedJSHeapSize??null;
                              for(let i=0;i<30;i++){
                                await new Promise(requestAnimationFrame);
                                const now=performance.now();frames.push(now-last);last=now;
                                if(heap!==null)heap=Math.max(heap,performance.memory.usedJSHeapSize);
                              }
                              frames.sort((a,b)=>a-b);
                              return{load_ms:load,frame_p95_ms:frames[Math.floor(frames.length*.95)],observed_js_heap_bytes:heap};
                              };
                              try{return await Promise.race([operation(),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('Pilot measurement timed out at '+stage)),30000)})]);}
                              finally{clearTimeout(timer);}
                            }''', {'url': '/__h3_pilot__/' + row['payload'], 'bytes': len(raw), 'sha256': row['sha256']}))
                        assert page.evaluate('window.__pilot.evidence') == payload['evidence'], 'original dates/coordinates must survive decoding'
                        assert page.evaluate('window.__pilot.sources') == payload['sources']
                        # Inspect after zooming into a cell, as a reader would from an overview.
                        # Pick a substantial interior, not a subpixel coastal sliver.
                        # This checks representative source clicks, not every cell boundary.
                        selected = max(payload['features'], key=lambda f: shape(f['geometry']).area)
                        geometry = shape(selected['geometry'])
                        point = geometry.representative_point()
                        page.evaluate('''bounds=>{window.atlas.map.fitBounds([[bounds[0],bounds[1]],[bounds[2],bounds[3]]],{padding:{left:25,right:25,top:150,bottom:document.querySelector('.timeline').offsetHeight+25},maxZoom:7,duration:0});}''', list(geometry.bounds))
                        page.wait_for_function('!window.atlas.map.isMoving()')
                        page.wait_for_function('window.atlas.map.isSourceLoaded("pilot-cells")')
                        # At max zoom a representative point can still sit under
                        # the caveat/timeline. Pan it into the uncovered map area,
                        # then verify and click the same geographic source cell.
                        page.evaluate('''p=>{const m=window.atlas.map,point=m.project(p);
                          const hit=document.elementFromPoint(point.x,point.y);
                          if(hit!==m.getCanvas()){
                            const bottom=document.querySelector('.map-caption').getBoundingClientRect().top;
                            m.panBy([0,point.y-(150+bottom)/2],{duration:0});
                          }}''', [point.x, point.y])
                        page.wait_for_function('!window.atlas.map.isMoving()')
                        position = page.evaluate('p=>window.atlas.map.project(p)', [point.x, point.y])
                        page.wait_for_function('arg=>window.atlas.map.queryRenderedFeatures(arg.point,{layers:["pilot-fill"]}).some(f=>f.properties.id===arg.id)', arg={'point':position,'id':selected['id']})
                        page.mouse.click(position['x'], position['y'])
                        page.wait_for_function('id=>window.__pilotClick===id', arg=selected['id'])
                        assert 'not observed adoption' in page.locator('#details').inner_text()
                        expected = sorted(source['url'] for source in payload['sources'])
                        actual = sorted(page.locator('#details a').evaluate_all('links=>links.map(a=>a.href)'))
                        assert actual == expected, (actual, expected)
                        if (row['system'], row['resolution']) in [('s2', 8), ('h3', 4)]:
                            shot(page, f'h3-pilot-{case}-{row["system"]}-{viewport}.png')
                        page.get_by_role('button', name='Close pilot details', exact=True).click()
                        result = {'case': case, 'system': row['system'], 'resolution': row['resolution'],
                                  'viewport': viewport, 'samples': args.samples, 'cells': row['cells'],
                                  'gzip_bytes': len(raw), 'source_click_passed': True,
                                  'load_median_ms': round(statistics.median(s['load_ms'] for s in samples), 2),
                                  'frame_p95_median_ms': round(statistics.median(s['frame_p95_ms'] for s in samples), 2),
                                  'observed_js_heap_max_bytes': max((s['observed_js_heap_bytes'] for s in samples if s['observed_js_heap_bytes'] is not None), default=None)}
                        results.append(result)
                        print(f'{viewport} {case} {row["system"]}:{row["resolution"]}: {result["load_median_ms"]} ms; source click passed', flush=True)
                    finish(page)
                except Exception:
                    shot(page,f'h3-pilot-{case}-{viewport}-failure.png')
                    raise
                finally:
                    context.close()
        browser.close()
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps({'schema_version': 1, 'platform': platform.platform(),
        'scope': 'Headless Chromium with local intercepted gzip payloads, production decoder and map worker/render. Mobile-sized desktop browser, not physical-phone performance. Heap samples exclude GPU/native allocations; timing/heap differences are exploratory, not a controlled device certification.',
        'rows': results}, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
