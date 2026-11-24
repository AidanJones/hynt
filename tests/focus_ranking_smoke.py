"""Territorial leaderboard, lifespan, spatial/confidence filters and mobile."""
from harness import URL, finish, launch, open_page, shot, sync_playwright, wait_ready

with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser)
    page.goto(URL + '/#y=117&l=polity&rank=1', wait_until='networkidle')
    wait_ready(page)
    assert page.locator('#ranking-list button').count() == 10
    page.locator('#ranking-list button').filter(has_text='Roman Empire').click()
    page.wait_for_function('!window.atlas.map.isMoving()')
    assert page.locator('#entity-lifespan svg').count() == 1
    assert 'Peak mapped extent' in page.locator('#entity-lifespan').inner_text()
    page.locator('#details .close').click()
    page.locator('#focus-filters>summary').click()
    for id, value in [('west', '-6'), ('south', '50'), ('east', '2'), ('north', '56')]:
        page.locator('#box-' + id).fill(value)
    page.locator('#apply-box').click()
    page.wait_for_function('window.atlas.state.bounds!==null')
    assert 'touching window' in page.locator('#feature-count').inner_text()
    assert page.evaluate('window.atlas.state.bounds') == [-6, 50, 2, 56]
    assert 'literal' in page.evaluate('JSON.stringify(window.atlas.map.getFilter("polity-fill"))')
    page.locator('#confidence-filter').select_option('unknown')
    page.reload(wait_until='networkidle')
    wait_ready(page)
    assert page.evaluate('window.atlas.state.bounds') == [-6, 50, 2, 56]
    assert page.locator('#confidence-filter').input_value() == 'unknown'
    shot(page, 'ranking-focus-desktop.png')
    page.locator('#focus-filters>summary').click()
    page.locator('#box-west').fill('20')
    page.locator('#box-east').fill('-20')
    page.locator('#apply-box').click()
    assert 'west < east' in page.locator('#box-error').inner_text()
    page.locator('#clear-box').click()
    assert page.evaluate('window.atlas.state.bounds') is None
    page.locator('#draw-box').click()
    page.mouse.move(800, 250)
    page.mouse.down()
    page.mouse.move(1000, 450, steps=8)
    page.mouse.up()
    page.wait_for_function('window.atlas.state.bounds!==null')
    assert page.locator('#draw-box').get_attribute('aria-pressed') == 'false'
    page.locator('#clear-box').click()
    page.set_viewport_size({'width': 390, 'height': 844})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    shot(page, 'ranking-focus-mobile.png')
    finish(page, browser)
    print('Territorial leaderboard, lifespan, spatial/confidence filters, reload and mobile passed.')
