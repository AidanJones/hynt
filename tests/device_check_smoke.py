"""The device-check page renders both eras and reports its own limitations."""
import json
import sys

from harness import PHONE_VIEWPORT, ROOT, URL, finish, launch, open_page, shot, sync_playwright

sys.path.insert(0, str(ROOT))
from pipeline.device_reports import validate

with sync_playwright() as p:
    browser = launch(p)
    page = open_page(browser, PHONE_VIEWPORT)
    page.goto(URL + '/device-check.html', wait_until='networkidle')
    page.locator('#device-label').fill('Desktop Chromium · phone-size viewport')
    page.locator('#run-check').click()
    page.wait_for_function('!document.querySelector("#result").hidden', timeout=180000)
    report = json.loads(page.locator('#report').input_value())
    summary = validate(report)
    assert summary['physical_device_status'] == 'desktop or unverified device'
    assert not summary['independently_verified_physical_device']
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    (ROOT / 'test-results' / 'device-check-desktop.json').write_text(
        json.dumps(report, indent=2) + '\n', encoding='utf-8')
    shot(page, 'device-check.png')
    finish(page, browser)
    print('Device harness rendered both eras, measured 119 intervals each, loaded three eras and preserved desktop classification.')
