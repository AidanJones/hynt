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


def check_external_link(page):
    page.goto(URL + '/?url-case=incoming#y=117&l=technology&t=writing', wait_until='networkidle')
    wait_ready(page)
    page.locator('#play').click()
    page.wait_for_function('window.atlas.state.year>117')
    page.evaluate('location.hash="#y=1771&t=mathematics&l=technology"')
    page.wait_for_function('window.atlas.state.year===1771&&window.atlas.state.technologyPackage==="mathematics"')
    assert page.evaluate('new URLSearchParams(location.hash.slice(1)).get("y")') == '1771'


def check_playback_writes(page,daily=False):
    target = 'date=0117-01-01%20CE' if daily else 'y=117'
    page.goto(URL + '/?url-case=' + ('daily' if daily else 'annual') + '#' + target, wait_until='networkidle')
    wait_ready(page)
    before = page.evaluate('window.atlas.state.day')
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
    shown = page.locator('#year-input').input_value()
    year = page.evaluate('window.atlas.state.year')
    assert f'{abs(year):,}'.replace(',', '') in shown.replace(',', ''), (shown, year)
    hash_year = page.evaluate("new URLSearchParams(location.hash.slice(1)).get('y')")
    assert hash_year == str(year), f'address bar says {hash_year}, the map is at {year}'
    if daily:
        assert page.evaluate('window.atlas.state.day') > before, 'daily playback must advance'
        assert page.evaluate('new URLSearchParams(location.hash.slice(1)).has("date")')
    else:
        assert year > 117, 'annual playback must advance'
    print(('daily' if daily else 'annual') + f': {writes} URL writes over {SECONDS} seconds',flush=True)


def check_scrub_writes(page):
    page.goto(URL + '/?url-case=scrub#y=117&l=polity',wait_until='networkidle')
    wait_ready(page)
    page.evaluate('''()=>{
      window.__writes=0;
      const original=history.replaceState.bind(history);
      history.replaceState=(...args)=>{window.__writes++;return original(...args)};
      const slider=document.querySelector('#year-slider');
      for(let i=0;i<20;i++){slider.value=Number(slider.value)+1;slider.dispatchEvent(new Event('input',{bubbles:true}));}
    }''')
    assert page.evaluate('window.__writes') <= 1, 'a drag must not flush every input event'
    page.locator('#year-slider').dispatch_event('change')
    assert page.evaluate('new URLSearchParams(location.hash.slice(1)).get("y")===String(window.atlas.state.year)')
    assert page.evaluate('window.__writes') <= 2


with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser)
    check_playback_writes(page)
    check_playback_writes(page,daily=True)
    check_scrub_writes(page)
    check_external_link(page)
    shot(page, 'url-writes.png')
    finish(page, browser)
    print('Playback writes the address bar about once a second and lands on the right year.')
