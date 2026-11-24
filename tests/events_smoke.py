"""1066 dated campaigns, the 476 transition, their sources and the mobile layout."""
from harness import URL, finish, launch, open_page, shot, sync_playwright, wait_ready

with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser)
    page.goto(URL + '/#y=1066&l=events', wait_until='networkidle')
    wait_ready(page)
    assert page.locator('[data-event="hastings"]').count() == 1
    assert page.locator('[data-event="stamford-bridge"]').count() == 1
    assert page.locator('[data-event="harald-1066"]').count() == 1
    page.locator('#campaign-day').fill('268')
    page.locator('#campaign-day').dispatch_event('input')
    page.wait_for_function('document.querySelectorAll("[data-event=\\"hastings\\"]").length===0')
    assert page.locator('[data-event="stamford-bridge"]').count() == 1
    page.reload(wait_until='networkidle')
    wait_ready(page)
    assert page.locator('#campaign-day').input_value() == '268'
    page.locator('#event-explorer>details>summary').click()
    page.locator('#event-list button').filter(has_text='William · landing').click()
    page.wait_for_function('!document.querySelector("#details").hidden')
    text = page.locator('#details').inner_text()
    assert 'Dated anchors' in text or 'DATED ANCHORS' in text
    assert page.locator('#details a[href*="historicengland.org.uk"]').count() > 0
    shot(page, 'events-desktop.png')
    page.locator('#details .close').click()
    page.locator('#event-list button').filter(has_text='Western imperial office').click()
    page.wait_for_function('!document.querySelector("#details").hidden')
    assert page.evaluate('window.atlas.state.year') == 476
    assert 'Italy' in page.locator('#details').inner_text()
    page.set_viewport_size({'width': 390, 'height': 844})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    shot(page, 'events-mobile.png')
    finish(page, browser)
    print('1066 dated campaigns/events, 476 relation, sources, mobile and reload passed.')
