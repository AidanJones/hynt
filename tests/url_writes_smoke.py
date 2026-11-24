"""Playback must not hammer the browser's navigation API.

`history.replaceState` is a main-thread navigation API that browsers throttle.
The atlas used to call it once per year tick, so a four-second playback at ten
years a second produced hundreds of navigation calls and visibly janked the
timeline. This script counts the calls during a real playback and checks that
the address bar still ends up on the right year.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tests'))

from harness import URL, finish, launch, open_page, shot, sync_playwright, wait_ready

SECONDS = 3


def check_playback_writes(page):
    page.goto(URL + '/#y=117', wait_until='networkidle')
    wait_ready(page)
    page.evaluate("""() => {
      window.__writes = 0;
      const original = history.replaceState.bind(history);
      history.replaceState = (...args) => { window.__writes++; return original(...args); };
    }""")

    page.locator('#play').click()
    page.wait_for_timeout(SECONDS * 1000)
    page.locator('#play').click()  # pause

    writes = page.evaluate('window.__writes')
    # Ten years a second for three seconds is thirty updates. One write a
    # second, plus the flush on pause, is at most five.
    assert writes <= 6, f'playback made {writes} replaceState calls; expected at most 6'
    assert writes >= 1, 'playback never updated the address bar'

    # The address bar has to agree with the year on screen.
    page.wait_for_timeout(1200)
    shown = page.locator('#year-input').input_value()
    year = page.evaluate('window.atlas.state.year')
    assert f'{abs(year):,}'.replace(',', '') in shown.replace(',', ''), (shown, year)
    hash_year = page.evaluate("new URLSearchParams(location.hash.slice(1)).get('y')")
    assert hash_year == str(year), f'address bar says {hash_year}, the map is at {year}'


with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser)
    check_playback_writes(page)
    shot(page, 'url-writes.png')
    finish(page, browser)
    print('Playback writes the address bar about once a second and lands on the right year.')
