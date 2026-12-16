"""Acceptance smoke for the native-vs-compiled comparison.

Runs the ORIGINAL experiments/lookup/smoke.py assertions against each variant, loaded by real
file:// navigation (page.goto) in an offline context, plus: no console errors / page errors, no
page requests other than file:/data:, keyboard path, 390px no horizontal overflow, and a
screenshot comparison against the baseline (same CSS => same pixels expected).

Usage: python smoke_all.py [--edit] [variant ...]   (variants: baseline native svelte; default all)
--edit also runs the standardized maintenance-edit assertions (patch-dependent badge + filter).
Env: CHROMIUM_PATH (default /usr/bin/google-chrome).
"""
from pathlib import Path
import hashlib, os, sys
from playwright.sync_api import sync_playwright, expect

HERE = Path(__file__).resolve().parent
VARIANTS = {
    'baseline': HERE / 'baseline' / 'index.html',
    'native': HERE / 'native' / 'index.html',
    'svelte': HERE / 'svelte' / 'dist' / 'index.html',
}
args = [a for a in sys.argv[1:] if not a.startswith('--')]
EDIT = '--edit' in sys.argv
chosen = args or list(VARIANTS)
executable = os.environ.get('CHROMIUM_PATH', '/usr/bin/google-chrome')


def watch(page, sink):
    page.on('pageerror', lambda e: sink['errors'].append('pageerror: ' + str(e)))
    page.on('console', lambda m: sink['errors'].append('console.' + m.type + ': ' + m.text) if m.type == 'error' else None)
    page.on('request', lambda r: None if r.url.startswith(('file:', 'data:')) else sink['external'].append(r.url))


def original_smoke(b, uri, sink):
    # --- verbatim logic of experiments/lookup/smoke.py, with set_content(html) -> goto(file uri) ---
    c = b.new_context(offline=True, viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    page = c.new_page(); watch(page, sink)
    page.goto(uri)
    expect(page.locator('#status')).to_have_text('Choose a category.')
    page.get_by_role('button', name='Start trial').tap()
    page.get_by_role('button', name='Item', exact=True).tap()
    page.get_by_role('button', name='Choose Healing reduction').tap()
    expect(page.locator('#trial')).to_contain_text('browse | item-heal')
    expect(page.locator('#trial')).to_contain_text('2 actions')
    page.get_by_role('button', name='Search', exact=True).tap()
    page.get_by_role('button', name='Start trial').tap()
    expect(page.locator('#query')).to_be_focused()
    page.locator('#query').fill('anti-heal')
    expect(page.locator('#status')).to_have_text('1 result(s)')
    page.get_by_role('button', name='Choose Healing reduction').tap()
    expect(page.locator('#trial')).to_contain_text('search | item-heal')
    expect(page.locator('#trial')).to_contain_text('2 actions')
    page.locator('#query').fill('notfound')
    expect(page.locator('#status')).to_have_text('No matches.')
    page.get_by_role('button', name='Reset', exact=True).tap()
    expect(page.locator('#status')).to_have_text('Enter a search term.')
    expect(page.locator('#trial')).to_have_text('No trial started.')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), '390px overflow'
    c.close()
    c = b.new_context(offline=True, viewport={'width': 1280, 'height': 720})
    page = c.new_page(); watch(page, sink)
    page.goto(uri)
    page.locator('#searchMode').focus()
    page.keyboard.press('Enter')
    expect(page.locator('#query')).to_be_focused()
    page.keyboard.type('rotation')
    page.keyboard.press('Tab')
    expect(page.get_by_role('button', name='Choose Map pressure')).to_be_focused()
    page.keyboard.press('Enter')
    expect(page.locator('#trial')).to_contain_text('concept-pressure')
    c.close()


def extra_checks(b, uri, sink):
    # Keyboard-only path from page top (Tab order, Space/Enter activation) incl. browse mode, no mouse.
    c = b.new_context(offline=True, viewport={'width': 1280, 'height': 720})
    page = c.new_page(); watch(page, sink)
    page.goto(uri)
    page.keyboard.press('Tab'); expect(page.locator('#browseMode')).to_be_focused()
    page.keyboard.press('Tab'); expect(page.locator('#searchMode')).to_be_focused()
    if EDIT:  # the edit's filter checkbox sits between the mode bar and the mode panels
        page.keyboard.press('Tab'); expect(page.locator('#hidePatch')).to_be_focused()
    page.keyboard.press('Tab'); expect(page.get_by_role('button', name='Hero', exact=True)).to_be_focused()
    page.keyboard.press('Tab'); page.keyboard.press('Space')
    expect(page.locator('#status')).to_have_text('2 result(s)')
    expect(page.get_by_role('button', name='Item', exact=True)).to_have_attribute('aria-pressed', 'true')
    # trial via keyboard: Start trial, then category, then choose -> 2 actions
    page.locator('#start').focus(); page.keyboard.press('Enter')
    expect(page.locator('#trial')).to_have_text('Trial running…')
    page.get_by_role('button', name='Concept', exact=True).focus(); page.keyboard.press('Enter')
    page.get_by_role('button', name='Choose Wave management').focus(); page.keyboard.press('Enter')
    expect(page.locator('#trial')).to_contain_text('browse | concept-wave')
    expect(page.locator('#trial')).to_contain_text('2 actions')
    # choose without a running trial
    page.get_by_role('button', name='Choose Map pressure').focus(); page.keyboard.press('Enter')
    expect(page.locator('#trial')).to_have_text('Selected concept-pressure. Start a trial to measure.')
    c.close()
    # 390px no overflow in every visible state (search with all results shown)
    c = b.new_context(offline=True, viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    page = c.new_page(); watch(page, sink)
    page.goto(uri)
    page.get_by_role('button', name='Search', exact=True).tap()
    page.locator('#query').fill('illustrative')
    expect(page.locator('#status')).to_have_text('6 result(s)')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), '390px overflow (6 results)'
    c.close()


def edit_checks(b, uri, sink):
    # Standardized maintenance edit: patchDependent badge (item-heal, item-move) + "Hide patch-dependent" filter.
    c = b.new_context(offline=True, viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    page = c.new_page(); watch(page, sink)
    page.goto(uri)
    hide = page.get_by_role('checkbox', name='Hide patch-dependent')
    expect(hide).not_to_be_checked()
    page.get_by_role('button', name='Item', exact=True).tap()
    expect(page.locator('#status')).to_have_text('2 result(s)')
    expect(page.locator('#results .badge')).to_have_count(2)
    expect(page.locator('#results .badge').first).to_have_text('Patch-dependent')
    page.get_by_role('button', name='Hero', exact=True).tap()
    expect(page.locator('#results .card')).to_have_count(2)
    expect(page.locator('#results .badge')).to_have_count(0)
    page.get_by_role('button', name='Item', exact=True).tap()
    hide.tap(); expect(hide).to_be_checked()
    expect(page.locator('#status')).to_have_text('No matches.')
    page.get_by_role('button', name='Search', exact=True).tap()
    page.locator('#query').fill('anti-heal')
    expect(page.locator('#status')).to_have_text('No matches.')
    page.locator('#query').fill('illustrative')
    expect(page.locator('#status')).to_have_text('4 result(s)')
    expect(page.locator('#results .badge')).to_have_count(0)
    hide.tap(); expect(hide).not_to_be_checked()
    expect(page.locator('#status')).to_have_text('6 result(s)')
    expect(page.locator('#results .badge')).to_have_count(2)
    page.locator('#query').fill('anti-heal')
    expect(page.locator('#results .card .badge')).to_have_text('Patch-dependent')
    # filter toggle counts as one action during a trial (same rule as other input events)
    page.get_by_role('button', name='Start trial').tap()
    hide.tap(); hide.tap()
    page.locator('#query').fill('mobility')
    page.get_by_role('button', name='Choose Movement upgrade').tap()
    expect(page.locator('#trial')).to_contain_text('search | item-move')
    expect(page.locator('#trial')).to_contain_text('4 actions')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), '390px overflow (edit)'
    c.close()
    # keyboard: checkbox is the Tab stop right after the Search mode button; Space toggles it;
    # original order query -> first Choose button is preserved
    c = b.new_context(offline=True, viewport={'width': 1280, 'height': 720})
    page = c.new_page(); watch(page, sink)
    page.goto(uri)
    page.locator('#searchMode').focus(); page.keyboard.press('Enter')
    expect(page.locator('#query')).to_be_focused()
    page.keyboard.type('illustrative')
    expect(page.locator('#status')).to_have_text('6 result(s)')
    page.locator('#searchMode').focus(); page.keyboard.press('Tab')
    expect(page.get_by_role('checkbox', name='Hide patch-dependent')).to_be_focused()
    page.keyboard.press('Space')
    expect(page.locator('#status')).to_have_text('4 result(s)')
    page.keyboard.press('Tab'); expect(page.locator('#query')).to_be_focused()
    page.keyboard.press('Tab'); expect(page.get_by_role('button', name='Choose Map pressure')).to_be_focused()
    c.close()


def screenshots(b, uri, repeats=3):
    # Desktop + mobile states; full-page PNG sha256 per state for cross-variant pixel comparison.
    # Chrome showed run-to-run antialiasing noise on the focus-ring corner (8x4 px) even baseline-vs-baseline,
    # so each state is rendered `repeats` times and a variant matches if any of its renders is byte-identical
    # to any baseline render of the same state.
    out = {}
    for _ in range(repeats):
        for k, h in _screens(b, uri).items():
            out.setdefault(k, set()).add(h)
    return out


def _screens(b, uri):
    out = {}
    for name, ctx in (('desk', {'viewport': {'width': 1280, 'height': 720}}),
                      ('m390', {'viewport': {'width': 390, 'height': 844}, 'is_mobile': True, 'has_touch': True})):
        c = b.new_context(offline=True, **ctx); page = c.new_page(); page.goto(uri)
        shot = lambda s: out.__setitem__(name + ':' + s, hashlib.sha256(page.screenshot(full_page=True, animations='disabled', caret='hide')).hexdigest()[:16])
        shot('initial')
        page.get_by_role('button', name='Item', exact=True).click(); shot('browse-item')
        page.get_by_role('button', name='Search', exact=True).click(); page.locator('#query').fill('illustrative'); shot('search-6')
        if EDIT:
            page.get_by_role('checkbox', name='Hide patch-dependent').click(); shot('search-hide')
        c.close()
    return out


failures, shots = [], {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=executable)
    print('Chromium', b.version, '| edit checks' if EDIT else '| base checks')
    for v in chosen:
        f = VARIANTS[v]
        uri = f.as_uri()
        sink = {'errors': [], 'external': []}
        try:
            original_smoke(b, uri, sink)
            extra_checks(b, uri, sink)
            if EDIT:
                edit_checks(b, uri, sink)
            assert not sink['errors'] and not sink['external'], sink
            shots[v] = screenshots(b, uri)
            print(f'PASS {v:8} {uri} sha256={hashlib.sha256(f.read_bytes()).hexdigest()[:16]} bytes={f.stat().st_size}')
        except Exception as e:  # report, keep going
            failures.append(v)
            print(f'FAIL {v:8} {type(e).__name__}: {str(e)[:600]}')
    b.close()
if 'baseline' in shots:
    for v, s in shots.items():
        if v == 'baseline':
            continue
        diff = [k for k in s if not (s[k] & shots['baseline'].get(k, set()))]
        print(f'PIXELS {v:8} vs baseline: ' + ('identical in all %d states' % len(s) if not diff else 'DIFFER in ' + ', '.join(diff)))
        if diff:
            failures.append(v + ':pixels')
print('RESULT', 'ALL PASS' if not failures else 'FAILURES: ' + ', '.join(failures))
sys.exit(1 if failures else 0)
