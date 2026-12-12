"""Help, visual keys and keyboard access stay usable without disturbing a view."""
from harness import (URL, expect, finish, launch, open_context_page, shot,
                     sync_playwright, wait_ready)


with sync_playwright() as p:
    browser = launch(p)
    for name, size in [('desktop', {'width': 1440, 'height': 1000}),
                       ('phone', {'width': 390, 'height': 844}),
                       ('small-phone', {'width': 320, 'height': 568})]:
        context, page = open_context_page(browser, size, reduced_motion='reduce')
        try:
            page.goto(URL+'/?guide='+name+'#y=1771&t=mathematics&l=technology&tc=model&c=-75,40,4', wait_until='networkidle')
            wait_ready(page)
            initial = page.evaluate('location.hash')
            # Each header action must be visible and hit-testable, even at 320px.
            assert page.evaluate('''() => ['help-button','map-key-button','about-button'].every(id=>{
              const e=document.getElementById(id), r=e.getBoundingClientRect();
              return r.left>=0 && r.right<=innerWidth && r.height>=44 && e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
            })''')
            page.get_by_role('button', name='Help', exact=True).click()
            help_dialog = page.get_by_role('dialog', name='Follow an idea through time.')
            expect(help_dialog).to_be_visible()
            expect(page.get_by_role('button', name='Close help', exact=True)).to_be_focused()
            expect(help_dialog).to_contain_text('Exact day')
            expect(help_dialog).to_contain_text('not probability scores')
            expect(help_dialog).to_contain_text('no civil year zero')
            page.keyboard.press('Shift+Tab')
            assert help_dialog.evaluate('(e)=>e===document.activeElement||e.contains(document.activeElement)')
            page.keyboard.press('Tab')
            expect(page.get_by_role('button', name='Close help', exact=True)).to_be_focused()
            help_dialog.evaluate('(e)=>e.scrollTop=e.scrollHeight')
            close = page.get_by_role('button', name='Close help', exact=True)
            assert close.evaluate('(e)=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight}')
            assert help_dialog.evaluate('(e)=>e.scrollWidth<=e.clientWidth')
            shot(page, 'help-bottom-'+name+'.png')
            page.keyboard.press('Escape')
            expect(help_dialog).not_to_be_visible()
            expect(page.locator('#help-button')).to_be_focused()
            assert page.evaluate('location.hash') == initial
            # Typing ? in the search must not invoke a global shortcut.
            page.locator('#search').fill('?')
            page.locator('#search').press('?')
            expect(help_dialog).not_to_be_visible()
            page.locator('#search').fill('')
            page.locator('#help-button').focus()
            page.keyboard.press('?')
            expect(help_dialog).to_be_visible()
            help_dialog.evaluate('(e)=>e.scrollTop=0')
            shot(page, 'help-'+name+'.png')
            page.get_by_role('button', name='Close help', exact=True).click()
            page.get_by_role('button', name='Map key', exact=True).click()
            key = page.get_by_role('dialog', name='Map key', exact=True)
            expect(key).to_be_visible()
            for text in ['Green · evidence cell', 'Blue · regional coverage', 'Ochre hatching',
                         'Teal · possible contact', 'Purple · relocation corridor', 'Blue-violet', 'Blank land']:
                expect(key).to_contain_text(text)
            assert key.locator('.legend-symbol').count() == 10
            assert key.evaluate('(e)=>e.scrollWidth<=e.clientWidth')
            shot(page, 'map-key-'+name+'.png')
            key.evaluate('(e)=>e.scrollTop=e.scrollHeight')
            page.get_by_role('button', name='Close map key', exact=True).click()
            expect(page.locator('#map-key-button')).to_be_focused()
            assert page.evaluate('location.hash') == initial
            # Opening a guide pauses playback instead of moving dates behind it.
            page.get_by_role('button', name='Play timeline', exact=True).click()
            page.get_by_role('button', name='Help', exact=True).click()
            expect(page.get_by_role('button', name='Play timeline', exact=True)).to_have_count(1)
            year = page.evaluate('window.atlas.state.year')
            page.wait_for_timeout(200)
            assert page.evaluate('window.atlas.state.year') == year
            page.locator('#help-start').click()
            expect(help_dialog).not_to_be_visible()
            expect(page.locator('#technology-package')).to_be_focused()
            expect(page.locator('#map-controls')).to_be_visible()
            assert page.evaluate('window.atlas.state.technologyCoverage') == 'model'
            page.get_by_role('button', name='About & sources ↗', exact=True).click()
            expect(page.get_by_role('dialog', name='The map is a question, not the final word.')).to_be_visible()
            page.keyboard.press('Escape')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            finish(page)
        except Exception:
            shot(page, 'help-failure-'+name+'.png')
            raise
        finally:
            context.close()
    browser.close()
print('Help, map key, keyboard/focus, pause and quick start passed on desktop and 390/320px phones.')
