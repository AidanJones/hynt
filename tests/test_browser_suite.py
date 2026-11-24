"""The browser scripts must share one setup, and must be able to fail.

Sixteen of the nineteen browser scripts used to copy the same launch,
viewport and error plumbing. That left the suite measuring two different
renderers, left three different default ports in circulation, and — because
no script captured console output — allowed a test to pass while the page
logged an error. The rest of the problems were tests that could not fail: an
unbounded loop, a fixed sleep, a click on "whatever happened to be first",
and an assertion that only applied to one case out of three.

These checks are static on purpose: they are about the shape of the suite,
so they hold before any browser is started.
"""
import re
from pathlib import Path

TESTS = Path(__file__).resolve().parent

# Every script that drives a browser.
SCRIPTS = sorted(
    path for path in TESTS.glob('*.py')
    if 'playwright' in path.read_text(encoding='utf-8')
    and path.name != 'harness.py'
    and not path.name.startswith('test_')
)

# The one script that is allowed to sleep: it holds a response back on purpose
# to simulate a slow network, which is not the same as waiting for the page.
DELIBERATE_DELAY = 'cross_era_smoke.py'


def source(name):
    return (TESTS / name).read_text(encoding='utf-8')


def test_the_suite_is_not_empty():
    assert len(SCRIPTS) >= 15, 'the browser scripts were not found'


def test_every_script_uses_the_shared_harness():
    for path in SCRIPTS:
        text = path.read_text(encoding='utf-8')
        assert 'from harness import' in text, f'{path.name} does not use the shared harness'


def test_no_script_launches_its_own_browser():
    for path in SCRIPTS:
        text = path.read_text(encoding='utf-8')
        assert 'chromium.launch(' not in text, f'{path.name} launches its own browser'
        assert 'from playwright.sync_api import' not in text, f'{path.name} imports Playwright directly'
        assert 'from playwright.async_api import' not in text, f'{path.name} imports Playwright directly'


def test_no_script_clicks_whatever_happens_to_be_first():
    for path in SCRIPTS:
        text = path.read_text(encoding='utf-8')
        assert '.first.click(' not in text, f'{path.name} clicks an order-dependent first match'


def test_no_script_loops_without_a_cap():
    for path in SCRIPTS:
        text = path.read_text(encoding='utf-8')
        assert not re.search(r'^\s*while\b', text, re.M), f'{path.name} has an unbounded loop'


def test_no_script_waits_by_sleeping():
    for path in SCRIPTS:
        text = path.read_text(encoding='utf-8')
        assert 'asyncio' not in text, f'{path.name} uses the async API'
        if path.name == DELIBERATE_DELAY:
            continue
        assert 'time.sleep(' not in text, f'{path.name} waits by sleeping'


def test_every_script_fails_on_a_page_error():
    for path in SCRIPTS:
        text = path.read_text(encoding='utf-8')
        assert 'finish(' in text, f'{path.name} never checks the page for errors'


def test_the_javascript_suite_does_not_assert_an_exact_call_count():
    text = (TESTS / 'performance.test.js').read_text(encoding='utf-8')
    assert not re.search(r'assert\.equal\(calls\.length,\s*[1-9]', text), (
        'the filter test pins an exact call count instead of the shape of the work')
