"""Source review, corrected identity, keyboard timeline and mobile controls."""
import re

from harness import URL, finish, launch, open_page, shot, sync_playwright, wait_ready

with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser)
    page.goto(URL + '/review.html', wait_until='networkidle')
    page.wait_for_selector('#review-results article')
    page.locator('#review-search').fill('Han Dynasty')
    assert page.locator('#review-results article').count() == 0
    page.locator('#review-search').fill('')
    page.locator('#review-kind').select_option('temporal')
    assert 'concurrent records' in page.locator('#review-results').inner_text()
    page.locator('#review-kind').select_option('spatial')
    hrefs = page.locator('#review-results article a').evaluate_all(
        'els => els.map(e => e.getAttribute("href"))')
    assert hrefs, 'the spatial review queue produced no links'
    assert all(href.startswith('./#y=') for href in hrefs), hrefs
    page.goto(URL + '/#y=117&l=polity', wait_until='networkidle')
    wait_ready(page)
    page.locator('#search').fill('Han Dynasty')
    han = page.locator('#search-results button[role="option"]').filter(has_text=re.compile(r'^Han Dynasty · '))
    assert han.count() == 1, f'expected one Han Dynasty result, got {han.count()}'
    han.click()
    page.wait_for_function('!window.atlas.map.isMoving()')
    assert page.evaluate('window.atlas.state.focus') == 'Q7209'
    assert 'Reviewed identity correction' in page.locator('#details').inner_text() or 'REVIEWED IDENTITY CORRECTION' in page.locator('#details').inner_text()
    assert page.locator('#details a[href="https://www.wikidata.org/wiki/Q7209"]').count() >= 1
    page.locator('#details .close').click()
    page.locator('#year-input').fill('1920')
    page.locator('#year-input').press('Enter')
    page.locator('#search').fill('British Empire')
    british = page.locator('#search-results button[role="option"]').filter(
        has_text=re.compile(r'^\(British Empire\) · '))
    assert british.count() == 1, f'expected one British Empire result, got {british.count()}'
    british.click()
    page.wait_for_function('document.querySelector("#details").textContent.includes("Multiple labels share this source identity")')
    page.wait_for_function('!window.atlas.map.isMoving()')
    assert 'multiple labels share this source identity' in page.locator('#details').inner_text().lower()
    assert page.locator('#details a[href*="review.html?entity="]').count() == 1
    page.locator('#details .close').click()
    page.locator('#focus-filters>summary').click()
    page.locator('#draw-box').click()
    page.keyboard.press('Escape')
    assert page.locator('#draw-box').get_attribute('aria-pressed') == 'false'
    page.locator('#year-slider').focus()
    page.keyboard.press('ArrowRight')
    assert page.evaluate('window.atlas.state.year') == 1921
    page.set_viewport_size({'width': 390, 'height': 844})
    page.locator('#controls-toggle').click()
    assert page.locator('#map-controls').is_hidden()
    page.locator('#controls-toggle').click()
    assert page.locator('#map-controls').is_visible()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    shot(page, 'polish-mobile.png')
    finish(page, browser)
    print('Source review, corrected identity, keyboard timeline, draw cancellation and mobile controls passed.')
