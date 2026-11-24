"""Culture polygons, their provenance, the timeline and the review queue."""
from harness import URL, finish, launch, open_page, shot, sync_playwright, wait_ready

with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser)
    page.goto(URL + '/#y=-5000&l=cultures&c=30,40,2.2', wait_until='networkidle')
    wait_ready(page)
    page.wait_for_function('document.querySelector("#culture-count").textContent.startsWith("3 selected")')
    page.locator('#culture-explorer>details>summary').click()
    page.locator('#culture-list button').filter(has_text='Ubaid').click()
    page.wait_for_function('!window.atlas.map.isMoving()')
    assert 'display assumption' in page.locator('#details').inner_text()
    assert page.locator('#details a[href="data/cultures/LICENSE.txt"]').count() == 1
    assert page.locator('#details a[href*="metmuseum.org"]').count() == 1
    page.wait_for_function('window.atlas.map.queryRenderedFeatures({layers:["culture-fill"]}).length>0')
    shot(page, 'cultures-desktop.png')
    page.locator('#details .close').click()
    page.reload(wait_until='networkidle')
    wait_ready(page)
    assert page.locator('#culture-kind').input_value() == 'culture:ubaid'
    page.locator('#year-input').fill('4000 BCE')
    page.locator('#year-input').press('Enter')
    page.wait_for_function('document.querySelector("#culture-count").textContent.startsWith("0 selected")')
    page.locator('#culture-kind').select_option('all')
    page.locator('#culture-tour').click()
    page.set_viewport_size({'width': 390, 'height': 844})
    page.locator('#culture-tour').click()
    page.locator('#controls-toggle').click()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    shot(page, 'cultures-mobile.png')
    page.goto(URL + '/review.html', wait_until='networkidle')
    page.locator('#review-kind').select_option('references')
    page.locator('#review-filter').select_option('corrected')
    assert page.locator('#review-results article').count() > 0
    assert page.locator('#review-results a[href*="oldid="]').count() > 0
    assert 'NaN' not in page.locator('#review-results').inner_text()
    page.locator('#review-filter').select_option('all')
    page.locator('#review-kind').select_option('temporal')
    page.locator('#review-filter').select_option('identical footprint')
    assert 'identical footprint' in page.locator('#review-results').inner_text()
    finish(page, browser)
    print('Culture polygons, provenance, timeline/filter state, mobile and classified review queue passed.')
