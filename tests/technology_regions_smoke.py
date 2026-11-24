"""Verify regional evidence, explicit assumptions, research links and URL state."""
from harness import (URL, click_list_entry, finish, launch, open_page, shot, sync_playwright,
                     wait_ready)

with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser)
    page.goto(URL + '/#y=117&t=writing&tc=polity&l=technology', wait_until='networkidle')
    wait_ready(page)
    assert 'inferred only' in page.locator('#technology-region-count').inner_text()
    page.get_by_text('Map-cell evidence & research gaps', exact=True).click()
    page.locator('#technology-area').fill('Europe')
    page.locator('#technology-research').select_option('inferred')
    # The list is filtered to Europe and to inferred cells; the test checks
    # that the panel describes the cell it actually clicked.
    click_list_entry(page, '#technology-region-list button')
    assert 'optional polity assumption' in page.locator('#details').inner_text().lower()
    assert 'Seed:' in page.locator('#details').inner_text()
    assert page.locator('#details a[href*="wikipedia.org/w/index.php"]').count() == 1
    assert page.locator('#details a[href*="cliopatria/tree"]').count() == 1
    shot(page, 'technology-regions-desktop.png')
    page.reload(wait_until='networkidle')
    wait_ready(page)
    assert page.locator('#technology-coverage').input_value() == 'polity'
    page.locator('#technology-coverage').select_option('evidence')
    page.wait_for_function('document.querySelector("#technology-region-count").textContent.includes("0 inferred only")')
    page.locator('#technology-package').select_option('mathematics')
    page.locator('#year-input').fill('1700 BCE')
    page.locator('#year-input').press('Enter')
    assert page.locator('[data-attestation="math-ybc7289"]').count() == 1
    page.get_by_text('Map-cell evidence & research gaps', exact=True).click()
    page.locator('#technology-area').fill('Africa')
    page.locator('#technology-research').select_option('direct')
    click_list_entry(page, '#technology-region-list button')
    assert 'Moscow Mathematical Papyrus' in page.locator('#details').inner_text()
    page.set_viewport_size({'width': 390, 'height': 844})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    shot(page, 'technology-regions-mobile.png')
    page.locator('#details .close').click()
    page.locator('#technology-coverage').select_option('off')
    page.wait_for_function('document.querySelector("#technology-regional-controls").hidden')
    page.locator('#technology-coverage').select_option('evidence')
    page.wait_for_function('window.atlas.map.querySourceFeatures("technology-regions").length>0')
    finish(page, browser)
    print('Regional technology desktop/mobile, chronology, assumptions, citations and reload passed.')
