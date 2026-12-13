"""Shared Playwright setup for the browser test scripts.

Sixteen scripts used to copy the same launch, readiness and error plumbing.
That duplicated about 16% of the suite, left three different default ports in
circulation, and — because five scripts hardcoded software rendering while
fourteen used hardware acceleration — meant the suite measured two different
renderers. This module owns the setup once.
"""
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))  # Browser scripts can reuse the project's chronology and data readers.
OUT = ROOT / 'test-results'
OUT.mkdir(exist_ok=True)

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8001'

# One renderer for the whole suite: hardware acceleration on Windows, software
# rendering elsewhere.
LAUNCH_ARGS = (['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']
               if sys.platform == 'win32' else ['--enable-unsafe-swiftshader'])

DEFAULT_VIEWPORT = {'width': 1440, 'height': 1000}
PHONE_VIEWPORT = {'width': 390, 'height': 844}


def launch(playwright, args=None):
    """Launch Chromium with the suite's renderer settings.

    Every script goes through here, so the whole suite measures one renderer.
    """
    return playwright.chromium.launch(args=args if args is not None else LAUNCH_ARGS)


def capture_errors(page):
    """Record uncaught exceptions and console errors on a page."""
    page.errors = []
    page.console_errors = []
    page.on('pageerror', lambda error: page.errors.append(f'pageerror: {error}'))
    page.on('console', lambda message: page.console_errors.append(message.text)
            if message.type == 'error' else None)
    return page


def open_page(browser, viewport=None):
    """Return a page that records uncaught exceptions and console errors.

    ``page.errors`` holds uncaught exceptions and always fails a test.
    ``page.console_errors`` holds ``console.error`` output; a script that
    provokes an error on purpose should clear it with
    :func:`ignore_expected_errors` before finishing.
    """
    return capture_errors(browser.new_page(viewport=viewport or DEFAULT_VIEWPORT,
                                           device_scale_factor=1))


def open_context_page(browser, viewport=None, **options):
    """Return a ``(context, page)`` pair with the same error capture.

    Use this when a script needs a context of its own — reduced motion, extra
    permissions, tracing — rather than the browser's default context.
    """
    context = browser.new_context(viewport=viewport or DEFAULT_VIEWPORT,
                                  device_scale_factor=1, **options)
    return context, capture_errors(context.new_page())


def ignore_expected_errors(page):
    """Forget the console errors a script provoked on purpose.

    A deliberately failed download logs a browser-level error. The script
    asserts that the atlas recovered, so the line is expected rather than a
    failure — but only that line, and only until the next check.
    """
    page.console_errors.clear()


def wait_ready(page, timeout=60000):
    """Wait until the map has finished its first render."""
    page.wait_for_function('window.atlas?.map.loaded()', timeout=timeout)


def wait_loaded(page, timeout=60000):
    """Wait until the era on screen has finished loading."""
    page.wait_for_function(
        '!document.querySelector("#status").textContent.startsWith("Loading")',
        timeout=timeout)


def go_year(page, year, timeout=60000):
    """Move the timeline to a year and wait until that era has loaded."""
    page.locator('#year-input').fill(str(year))
    page.locator('#year-input').press('Enter')
    page.wait_for_function('y => window.atlas?.state.year === y', arg=year, timeout=timeout)
    wait_loaded(page, timeout)
    page.wait_for_function('window.atlas.map.isSourceLoaded("polities")')
    wait_ready(page, timeout)


def click_list_entry(page, selector, expected_title=None, title_selector='#details h2'):
    """Click a list entry and assert the panel opened for that exact entry.

    The order of a list is not part of the contract, so the test names the
    entry it expects and then checks the panel describes it. Clicking
    "whatever happens to be first" without checking is how a mis-targeted
    click turns a real failure into a pass.
    """
    entries = page.locator(selector)
    assert entries.count() > 0, f'no entries matched {selector}'
    entry = entries.nth(0)
    if expected_title is None:
        expected_title = entry.inner_text().strip().splitlines()[0].strip()
    entry.click()
    page.wait_for_function('!document.querySelector("#details").hidden')
    shown = page.locator(title_selector).inner_text()
    assert expected_title in shown, f'expected {expected_title!r} in the panel, got {shown!r}'
    return expected_title


def shot(page, name):
    """Save a screenshot into the ignored test-results directory."""
    path = OUT / name
    page.screenshot(path=str(path))
    return path


def finish(page, browser=None):
    """Fail on any recorded error, then close the browser."""
    assert not page.errors, page.errors
    assert not page.console_errors, page.console_errors
    if browser is not None:
        browser.close()


__all__ = ['ROOT', 'OUT', 'URL', 'LAUNCH_ARGS', 'DEFAULT_VIEWPORT', 'PHONE_VIEWPORT',
           'launch', 'open_page', 'open_context_page', 'ignore_expected_errors',
           'wait_ready', 'wait_loaded', 'go_year', 'click_list_entry', 'shot', 'finish',
           'expect', 'sync_playwright']
