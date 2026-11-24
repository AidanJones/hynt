"""Check that date decisions and historical interpretation notes reach the viewer."""
import re
import sys

from harness import URL, finish, launch, open_page, sync_playwright, wait_loaded, wait_ready

# Each case names the polity, the phrase the viewer must explain, and the
# year to look it up in.
CASES = [
    ('-1', 'Roman Empire', 'upstream inclusive endpoint'),
    ('1280', 'Mongol Empire', 'separate khanates'),
    ('1920', 'British Empire', 'double-count'),
]

with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser)
    page.goto(URL, wait_until='networkidle')
    wait_ready(page)
    for year, name, expected in CASES:
        page.locator('#year-input').fill(year)
        page.locator('#year-input').press('Enter')
        wait_loaded(page)
        page.locator('#search').fill(name)
        option = page.locator('#search-results button[role="option"]').filter(
            has_text=re.compile(r'^\(?' + re.escape(name) + r'\)? ·'))
        assert option.count() == 1, f'expected exactly one search result for {name}, got {option.count()}'
        option.click()
        page.wait_for_function('!document.querySelector("#details").hidden')
        text = page.locator('#details').inner_text()
        assert expected in text, text
        # No case may present a civil year zero, whichever record it shows.
        # The digit must stand alone: "1920 CE" is a year, not a year zero.
        assert not re.search(r'(?<![\d,])0 CE\b', text), text
        page.locator('#details .close').click()
    finish(page, browser)
    print('Date-boundary explanation and Mongol/British interpretation notes passed.')
