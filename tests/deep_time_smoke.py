"""Exercise expanded technologies and deep-time stories in a real browser."""
from harness import URL, finish, launch, open_page, shot, sync_playwright, wait_loaded, wait_ready


def year(page, text):
    """Move to a year written the way the input expects it."""
    page.locator('#year-input').fill(text)
    page.locator('#year-input').press('Enter')
    wait_loaded(page)


with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser)
    page.goto(URL, wait_until='networkidle')
    wait_ready(page)
    if page.locator('#technology-explorer').get_attribute('open') is None:
        page.locator('#technology-explorer>summary').click()
    page.locator('#technology-package').select_option('writing')
    year(page, '1200 BCE')
    assert page.locator('[data-attestation="writing-anyang"]').count() == 1
    assert page.locator('[data-attestation="writing-uruk"]').count() == 1
    page.locator('#technology-package').select_option('paper')
    year(page, '950')
    assert page.locator('[data-attestation="paper-egypt"]').count() == 1
    assert page.locator('[data-attestation="paper-diamond-sutra"]').count() == 1
    assert page.locator('[data-attestation="paper-rittenhouse"]').count() == 0
    page.locator('.technology-journey>summary').click()
    page.locator('#technology-trail button').filter(has_text='Paper cut-out').click()
    assert page.locator('#details a').filter(has_text='1978.546.42').count() == 1
    page.locator('#details .close').click()
    page.locator('#technology-toggle').uncheck()
    page.locator('#britain-toggle').uncheck()
    page.locator('#migration-toggle').check()
    page.locator('#migration-tour').click()
    page.wait_for_function('window.atlas.state.year===-98051&&!window.atlas.map.isMoving()')
    assert page.locator('#year-output').inner_text() == '100,000 BP'
    assert page.locator('.migration-marker').count() == 0
    page.locator('#year-slider').focus()
    page.keyboard.press('ArrowRight')
    assert page.locator('#year-output').inner_text() == '99,000 BP'
    year(page, '55000 BP')
    assert page.locator('[data-migration="later-out-of-africa"]').count() == 1
    assert page.locator('[data-migration="madjedbebe"]').count() == 1
    assert page.locator('[data-migration="white-sands"]').count() == 0
    page.wait_for_function('window.atlas.map.isSourceLoaded("migrations")')
    assert page.evaluate('window.atlas.map.querySourceFeatures("migrations").length') > 0
    year(page, '45000 BP')
    assert page.locator('[data-migration="bacho-kiro"]').count() == 1
    year(page, '22000 BP')
    assert page.locator('[data-migration="white-sands"]').count() == 1
    page.locator('#migration-explorer>details>summary').click()
    page.locator('#migration-list button').filter(has_text='White Sands').click()
    page.wait_for_function('!window.atlas.map.isMoving()')
    assert 'route' in page.locator('#details').inner_text().lower()
    assert page.locator('#details a[href*="usgs.gov"]').count() == 1
    shot(page, 'migration-desktop.png')
    page.reload(wait_until='networkidle')
    wait_ready(page)
    assert page.locator('#migration-story').input_value() == 'white-sands'
    assert page.locator('#year-output').inner_text() == '23,000 BP'
    page.set_viewport_size({'width': 390, 'height': 844})
    page.locator('#migration-explorer>details>summary').click()
    page.locator('#migration-list button').filter(has_text='Madjedbebe').click()
    page.wait_for_function('!window.atlas.map.isMoving()')
    assert page.locator('#details h2').inner_text() == 'Sahul · Madjedbebe occupation'
    assert 'OSL' in page.locator('#details').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    shot(page, 'migration-mobile.png')
    finish(page, browser)
    print('Expanded technology and migration desktop/mobile checks passed.')
