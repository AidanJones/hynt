"""Check worker decode errors, retries and out-of-order era responses."""
import sys
import time

from harness import URL, finish, ignore_expected_errors, launch, open_page, sync_playwright, wait_ready

# The route handler holds one response back on purpose, to prove that a slow
# era does not overtake a later one. That is a simulated network delay, not a
# wait for the page.
SLOW_RESPONSE_SECONDS = 1


with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser)
    page.goto(URL, wait_until='networkidle')
    wait_ready(page)

    def delayed(route):
        time.sleep(SLOW_RESPONSE_SECONDS)
        route.continue_()

    page.route('**/era_1700_1800.json.gz*', delayed)

    def year(value):
        page.locator('#year-input').fill(str(value))
        page.locator('#year-input').press('Enter')

    year(1750)
    year(1920)
    page.wait_for_function('window.atlas.state.year===1920&&window.atlas.features.length>0&&!document.querySelector("#status").textContent.startsWith("Loading")')
    # The late reply must not replace the era that is already on screen.
    page.wait_for_function('window.atlas.map.isSourceLoaded("polities")')
    assert page.evaluate('window.atlas.features.every(f=>f.properties.from<1950&&f.properties.to>1900)')
    assert 'y=1920' in page.url

    page.route('**/era_1500_1600.json.gz*', lambda route: route.fulfill(status=200, body=bytes([31, 139, 0, 1])))
    year(1550)
    page.wait_for_function('!document.querySelector("#retry").hidden')
    assert page.evaluate('window.atlas.features.length===0')
    # The corrupt download is expected to log one browser error.
    ignore_expected_errors(page)
    page.unroute('**/era_1500_1600.json.gz*')
    page.locator('#retry').click()
    page.wait_for_function('document.querySelector("#retry").hidden&&window.atlas.features.length>0&&window.atlas.map.loaded()')
    assert page.evaluate('window.atlas.map.queryRenderedFeatures({layers:["polity-fill"]}).length>0')
    finish(page, browser)
    print('Cross-era race, corrupt worker decode and retry passed.')
