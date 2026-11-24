"""Religion type separation, the 750 comparison, the dated majority and mobile."""
from harness import URL, finish, launch, open_page, shot, sync_playwright, wait_ready

with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser)
    page.goto(URL + '/#y=750&l=polity,religion&compare=religion&c=30,30,2.4', wait_until='networkidle')
    wait_ready(page)
    page.wait_for_function('document.querySelector("#religion-count").textContent.startsWith("2 mapped")')
    assert page.locator('#comparison-map canvas').count() == 1
    page.wait_for_function('window.atlas.comparisonMap?.loaded()')
    page.evaluate('window.atlas.map.jumpTo({center:[32,31],zoom:2.5})')
    page.wait_for_function('Math.abs(window.atlas.comparisonMap.getCenter().lng-32)<0.001')
    page.evaluate('window.atlas.comparisonMap.jumpTo({center:[35,32],zoom:2.6})')
    page.wait_for_function('Math.abs(window.atlas.map.getCenter().lng-35)<0.001')
    assert 'Official religion' in page.locator('#religion-mode-label').inner_text()
    page.locator('#religion-list button').filter(has_text='Umayyad').click()
    page.wait_for_function('!document.querySelector("#details").hidden')
    assert 'majority' in page.locator('#details').inner_text()
    assert page.locator('#details a[href*="metmuseum.org"]').count() == 1
    shot(page, 'religion-desktop.png')
    page.locator('#details .close').click()
    page.locator('#religion-majority-tour').click()
    page.wait_for_function('document.querySelector("#religion-count").textContent.startsWith("1 mapped")')
    # One observation is left, so the test clicks that one and checks it is
    # the majority record rather than whatever the list happened to show.
    observation = page.locator('#religion-list button')
    assert observation.count() == 1, f'expected one observation, got {observation.count()}'
    label = observation.inner_text().strip()
    observation.click()
    page.wait_for_function('!document.querySelector("#details").hidden')
    assert '79.8%' in page.locator('#details').inner_text()
    assert label in page.locator('#details h2').inner_text()
    page.locator('#details .close').click()
    page.reload(wait_until='networkidle')
    wait_ready(page)
    assert page.locator('#religion-kind').input_value() == 'majority'
    assert page.locator('#religion-compare').is_checked()
    page.locator('#year-input').fill('2012')
    page.locator('#year-input').press('Enter')
    page.wait_for_function('document.querySelector("#religion-count").textContent.startsWith("0 mapped")')
    page.set_viewport_size({'width': 390, 'height': 844})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    shot(page, 'religion-mobile.png')
    page.locator('#religion-compare').uncheck()
    assert page.locator('#comparison-map').is_hidden()
    finish(page, browser)
    print('Religion type separation, 750 comparison, dated majority, reload and mobile passed.')
