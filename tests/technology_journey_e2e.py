"""Behavioural journeys through the real atlas, using its visible controls.

Run: python tests/technology_journey_e2e.py http://127.0.0.1:8001
Screenshots, Playwright traces and scenario results are saved to test-results/.
"""
import json
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8001'
OUT = Path(__file__).resolve().parents[1] / 'test-results'
OUT.mkdir(exist_ok=True)
results = []


def ready(page, path=''):
    page.goto(URL + '/' + path, wait_until='networkidle')
    page.wait_for_function('window.atlas?.map.loaded()', timeout=60000)


def year(page, label):
    expect(page.locator('#year-input')).to_have_value(label)


def show_controls(page):
    if page.locator('#map-controls').is_hidden():
        page.get_by_role('button', name='Show controls', exact=True).click()


with sync_playwright() as p:
    browser = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] if sys.platform == 'win32' else ['--enable-unsafe-swiftshader'])
    for name, viewport in [('desktop', {'width':1440, 'height':1000}), ('mobile', {'width':390, 'height':844})]:
        context = browser.new_context(viewport=viewport, reduced_motion='reduce', permissions=['clipboard-read', 'clipboard-write'])
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        try:
            # A new reader can find the journey without knowing a URL parameter.
            ready(page)
            page.get_by_role('button', name='Explore technology spread').click()
            year(page, '3,200 BCE')
            expect(page.locator('#technology-first')).to_be_disabled()
            expect(page.locator('#technology-previous')).to_be_disabled()
            expect(page.locator('[data-attestation]')).to_have_count(2)
            expect(page.locator('[data-attestation="writing-uruk"]')).to_have_class(re.compile(r'\buncertain\b'))
            page.get_by_role('button', name='Next evidence date', exact=True).click()
            year(page, '2,600 BCE')
            expect(page.locator('[data-attestation]')).to_have_count(3)
            expect(page.locator('[data-attestation="writing-uruk"]')).not_to_have_class(re.compile(r'\buncertain\b'))
            page.get_by_role('button', name='Previous evidence date', exact=True).click()
            year(page, '3,200 BCE')
            expect(page.locator('[data-attestation="writing-harappa"]')).to_have_count(0)
            # Inspect an actual map marker, its caveat and working source links.
            page.locator('[data-attestation="writing-uruk"]').click()
            expect(page.locator('#details')).to_contain_text('Proto-cuneiform at Uruk')
            expect(page.locator('#details')).to_contain_text('do not establish continuous use')
            assert page.locator('#details a[href^="https://"]').count() > 0
            page.get_by_role('button', name='Close technology details').click()
            # The complete writing journey accumulates evidence without inventing a China transfer.
            while page.locator('#technology-next').is_enabled():
                page.locator('#technology-next').click()
            year(page, '43 CE')
            expect(page.locator('[data-attestation]')).to_have_count(8)
            expect(page.locator('#technology-progress')).to_contain_text('latest selected date reached')
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-region-fill"]}).length>0')
            # Share through the actual copy-link button; reload preserves year/package/coverage.
            page.get_by_role('button', name='Copy view link').click()
            shared = page.evaluate('navigator.clipboard.readText()')
            assert '#y=43&' in shared and 't=writing' in shared
            page.goto(shared, wait_until='networkidle')
            year(page, '43 CE')
            expect(page.locator('#technology-package')).to_have_value('writing')
            expect(page.locator('#technology-coverage')).to_have_value('model')
            # Independent packages start at their own sources, with usable touch/keyboard navigation.
            for package, first, marker in [('iron','930 BCE','iron-hammeh'), ('mathematics','1,850 BCE','math-moscow-papyrus'), ('algebra','628 CE','algebra-bhinmal')]:
                show_controls(page)
                if not page.get_by_label('Follow a technology package').is_visible():
                    page.locator('#technology-explorer>summary').click()
                page.get_by_label('Follow a technology package').select_option(package)
                page.get_by_role('button', name='Start at first selected evidence').click()
                year(page, first)
                expect(page.locator(f'[data-attestation="{marker}"]')).to_have_count(1)
                expect(page.locator('#technology-previous')).to_be_disabled()
            page.locator('#technology-next').focus()
            page.keyboard.press('Enter')
            year(page, '820 CE')
            page.get_by_role('button', name='Next evidence date', exact=True).click()
            year(page, '1,145 CE')
            expect(page.locator('#technology-next')).to_be_disabled()
            page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["technology-links"]}).length>0')
            if name == 'mobile':
                show_controls(page)
                page.get_by_role('button', name='Hide controls', exact=True).click()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            for id in ['technology-first', 'technology-previous', 'technology-next']:
                bounds = page.locator('#' + id).bounding_box()
                assert bounds['height'] >= 44 and bounds['y'] >= 0 and bounds['y'] + bounds['height'] <= viewport['height'], bounds
            page.screenshot(path=str(OUT / f'technology-journey-{name}.png'))
            assert not errors, errors
            results.append({'scenario':f'{name}: discover, writing chronology, source, share, iron/maths/algebra, keyboard', 'passed':True})
        except Exception:
            page.screenshot(path=str(OUT / f'technology-journey-{name}-failure.png'))
            raise
        finally:
            context.tracing.stop(path=str(OUT / f'technology-journey-{name}.zip'))
            context.close()

    # A partial network failure must not strand a reader or remove the evidence markers.
    context = browser.new_context(viewport={'width':1440, 'height':1000})
    page = context.new_page()
    page.route('**/data/technology-regions.json', lambda route: route.abort(), times=1)
    ready(page, '#y=117&t=writing&l=technology&tc=evidence')
    page.get_by_role('button', name='Retry regional evidence').wait_for(state='visible')
    expect(page.locator('[data-attestation="writing-uruk"]')).to_have_count(1)
    page.get_by_role('button', name='Retry regional evidence').click()
    expect(page.locator('#technology-region-count')).to_contain_text('0 inferred only')
    page.get_by_label('Regional coverage').select_option('polity')
    expect(page.locator('#technology-region-count')).not_to_contain_text(re.compile(r'\b0 inferred only\b'))
    page.get_by_text('Map-cell evidence & research gaps',exact=True).click()
    page.get_by_label('Show map cells').select_option('inferred')
    page.locator('#technology-region-list button').first.click()
    expect(page.locator('#details')).to_contain_text('Optional polity assumption')
    expect(page.locator('#details')).to_contain_text('Seed:')
    page.get_by_label('Regional coverage').select_option('evidence')
    expect(page.locator('#technology-region-count')).to_contain_text('0 inferred only')
    expect(page.locator('#details')).to_contain_text('No direct evidence entered by this year')
    results.append({'scenario':'regional download retry and explicit reversible polity assumptions', 'passed':True})
    context.close()
    browser.close()

(OUT / 'technology-journey-results.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
print(json.dumps(results, indent=2))
