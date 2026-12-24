#!/usr/bin/env python3
"""Browser checks (D-10): render the site in Chrome at desktop and phone widths and fail on
- the page scrolling sideways (any width),
- a console error or uncaught exception,
- the contact form not opening the GitHub contact form,
- the playbook page scrolling sideways or erroring (B5), or its route tool giving the wrong route (B6),
- any serious or critical axe-core WCAG 2.2 AA failure on the portal in light or dark mode (B7),
- page search not reaching sections below the hero (B8, D-36), or Escape not closing the menu (B9, D-37),
- the masthead wrapping its menu labels or tagline on a laptop screen (B10, D-39),
- more than one section or chapter showing at a time, or a link landing on nothing visible (B12, D-47),
- a plain question finding nothing useful in search (B13, D-48),
- the answers sitting far down a phone screen (B14, D-49).
B1 to B11 load the page with ?view=all, so they still cover every section; B12 to B16 use the page as a reader gets it,
B15 runs axe-core on the home, chapter, tool and search views, and B16 opens a view by its address and expects its top (D-51).

Run: python3 tools/check_browser.py [--break overflow|consoleerror|contact|evidence]
--break injects a deliberate fault so CI proves each check fails when it should (a vaccination).
Uses the Chrome installed on the runner (CHROME env var, default /usr/bin/google-chrome); no browser download.
"""
import argparse
import asyncio
import functools
import http.server
import os
import re
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTACT = 'https://github.com/cyberdudeuk/ai-capability-governance/issues/new?template=contact.yml'
BREAKS = {
    'overflow': "document.querySelector('#start-here').insertAdjacentHTML('beforeend','<div style=\"width:2000px;height:2px\"></div>')",
    'consoleerror': "console.error('deliberate break')",
    'contact': "document.getElementById('cfIssue').replaceWith(document.getElementById('cfIssue').cloneNode(true))",
    'evidence': "document.getElementById('evGo').replaceWith(document.getElementById('evGo').cloneNode(true))",
    'route': "document.getElementById('routeForm').replaceWith(document.getElementById('routeForm').cloneNode(true))",
    'pboverflow': "document.querySelector('#playbook').insertAdjacentHTML('beforeend','<div style=\"width:2000px;height:2px\"></div>')",
}
PB_BREAKS = {'route', 'pboverflow', 'tablecrush'}
CRUSHED_JS = '''[...document.querySelectorAll('.pb-table td')].filter(c => {
  const w = c.getBoundingClientRect().width; if (!w || w >= 6 * parseFloat(getComputedStyle(c).fontSize)) return false;  // crushed means under six characters wide
  const words = c.textContent.trim().split(/\\s+/).length; if (words < 3) return false;
  const rg = document.createRange(); rg.selectNodeContents(c);
  const lines = new Set([...rg.getClientRects()].map(r => Math.round(r.top))).size;  // the text's own lines, not the row height
  return lines >= words; }).map(c => c.textContent.trim().slice(0, 30))'''
# D-44: wide tables shrank to fit a phone, one word a line. The break removes the minimum width.
BREAKS['tablecrush'] = "document.head.insertAdjacentHTML('beforeend','<style>.pb-table{min-width:0!important}</style>')"
BREAKS['search'] = "document.getElementById('siteSearch').replaceWith(document.getElementById('siteSearch').cloneNode(true))"
BREAKS['menuescape'] = "document.addEventListener('keydown', e => { if (e.key === 'Escape') e.stopImmediatePropagation(); }, true)"
BREAKS['mastwrap'] = "document.head.insertAdjacentHTML('beforeend','<style>.brand{flex:0 0 150px!important}</style>')"
BREAKS['mastspill'] = "document.head.insertAdjacentHTML('beforeend','<style>.hdr{flex-wrap:wrap!important}.brand{flex:0 0 100%!important}</style>')"
BREAKS['whitehigh'] = "document.head.insertAdjacentHTML('beforeend','<style>.pb-drawer{background:#fbfcfe!important}</style>')"
BREAKS['tablehead'] = "document.head.insertAdjacentHTML('beforeend','<style>.table-scroll thead th{position:sticky!important;top:70px!important}</style>')"
BREAKS['oneview'] = "document.head.insertAdjacentHTML('beforeend','<style>html.view-one .v-off{display:block!important}</style>')"
BREAKS['plainsearch'] = "document.getElementById('homeSearch').replaceWith(document.getElementById('homeSearch').cloneNode(true))"
BREAKS['buried'] = "document.getElementById('top').insertAdjacentHTML('beforeend','<div style=\"height:3000px\"></div>')"
BREAKS['viewcontrast'] = "document.head.insertAdjacentHTML('beforeend','<style>.vs label,.pb-step-t{color:#8aa6ff!important;background:#fff}</style>')"
BREAKS['landing'] = ''  # applied before the page loads: a late nudge of 19px, the size of the real fault
NUDGE = "window.addEventListener('load', () => setTimeout(() => scrollTo({top: 19, behavior: 'instant'}), 300))"
VIEW_BREAKS = {'landing', 'oneview', 'plainsearch', 'buried', 'viewcontrast'}
LAYOUT_BREAKS = {'mastwrap', 'mastspill', 'whitehigh', 'tablehead'}  # these need only B10 and B17 to B19
# B13: questions in ordinary words, and where a good search should send the reader (any one of these in the top three).
ASK = {
    'which AI tools are approved': ['#q-approved'], 'can I use Copilot with sensitive information': ['#q-sensitive'],
    'rules for using AI safely': ['#q-rules'], 'how do I build an agent': ['#q-agents'], 'note taker': ['#q-notes'],
    'is there a prompt library': ['#q-prompts'], 'training courses': ['#q-training'], 'does it work with a screen reader': ['#q-access'],
    'carbon footprint': ['#q-green'], 'will AI take my job': ['#q-jobs'], 'business case': ['#q-buy', '#ch-value'],
    'DPIA': ['#q-dpia'], 'meaningful human involvement': ['#term-'], 'red teaming': ['#ch-', '#term-'], 'quantum': ['#tool-pqc'],
}
BREAKS['contrast'] = "document.querySelector('.btn-primary').style.color = '#d9e5ff'"
AXE = ROOT / 'node_modules' / 'axe-core' / 'axe.min.js'
AXE_RUN = ("async () => (await axe.run(document, {runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']}))"
           ".violations.filter(v => v.impact === 'serious' || v.impact === 'critical').map(v => v.id + ' x' + v.nodes.length)")

# D-61: axe skips text over a gradient or pattern, so for the contrast run the decoration is swapped for one flat colour:
# the least favourable point of each gradient. The run also fails if axe still could not judge some text there.
FLAT = '''document.head.insertAdjacentHTML('beforeend', `<style>.site-header::before,.site-header::after,.ph-card::before,.ph-card::after,.steps>li::before{content:none!important}
  .site-header,.hero-card,.site-footer{background:#36418c!important}.ph-card{background:var(--tint2)!important}</style>`)'''
UNSEEN = '''async () => (await axe.run(document, {runOnly: ['color-contrast']})).incomplete.flatMap(v => v.nodes)
  .filter(n => ['pseudoContent', 'bgGradient'].includes(n.any[0]?.data?.messageKey)).map(n => String(n.target[0])).slice(0, 5)'''


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


async def run(brk):
    from playwright.async_api import async_playwright
    srv = serve()
    home = f'http://127.0.0.1:{srv.server_address[1]}/index.html'
    url = home + '?view=all'
    found = []
    # A vaccination runs only the half of the checks its break is aimed at, so CI stays well inside its limit (D-45).
    sizes = () if brk in VIEW_BREAKS else ((1280, 900, 'desktop'), (390, 844, 'phone'), (320, 640, 'small phone'))
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        for w, h, name in () if brk in LAYOUT_BREAKS else sizes:
            pg = await b.new_page(viewport={'width': w, 'height': h})
            errs = []
            pg.on('console', lambda m, errs=errs: errs.append(m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e, errs=errs: errs.append(str(e)))
            await pg.goto(url, wait_until='load')
            if brk in BREAKS and brk not in PB_BREAKS | VIEW_BREAKS and brk != 'contrast':
                await pg.evaluate(BREAKS[brk])
            sw = await pg.evaluate('document.documentElement.scrollWidth')
            if sw > w:
                found.append(f'B1 {name}: page is {sw}px wide on a {w}px screen (scrolls sideways)')
            if errs:
                found.append(f'B2 {name}: console errors: {errs[:3]}')
            if name == 'desktop':
                await pg.evaluate('window.__opened = null; window.open = function (u) { window.__opened = u; return null; }')
                await pg.fill('#cf-subject', 'Check'); await pg.fill('#cf-msg', 'Check')
                await pg.check('#cf-consent'); await pg.click('#cfIssue')
                opened = await pg.evaluate('window.__opened') or ''
                if not opened.startswith(CONTACT):
                    found.append(f'B3 contact form opened {opened[:80] or "nothing"}, not the GitHub contact form')
                # B4: the evidence pack records the data definitions an agent's answer relied on, and only when given.
                await pg.evaluate("document.getElementById('tool-evidence').open = true")
                await pg.click('#evGo')
                empty = await pg.inner_text('#evOut')
                await pg.fill('#ev-defs', 'Household - person_household - unknown')
                await pg.click('#evGo')
                given = await pg.inner_text('#evOut')
                if 'Data definitions relied on' in empty or 'Household' not in given or 'not certified' not in given:
                    found.append('B4 evidence pack does not record the data definitions relied on')
                # B8 (D-36): page search reaches sections below the hero. Each term lives only in a lower section.
                await pg.click('#searchBtn')
                for term in ('toolkit', 'triage', 'roadmap'):
                    await pg.fill('#siteSearch', term)
                    await pg.wait_for_timeout(250)
                    msg = await pg.inner_text('#ssCount')
                    if not re.match(r'[1-9]', msg):
                        found.append(f'B8 page search found nothing for "{term}": {msg[:60] or "no answer"}')
                await pg.fill('#siteSearch', '')
                await pg.click('#searchBtn')
            if name == 'phone':
                # B9 (D-37): Escape closes the open menu and hands focus back to the Menu button.
                await pg.click('#navToggle')
                await pg.keyboard.press('Escape')
                state = await pg.evaluate("[navToggle.getAttribute('aria-expanded'), document.activeElement.id]")
                if state != ['false', 'navToggle']:
                    found.append(f'B9 Escape did not close the menu (aria-expanded={state[0]}, focus on #{state[1]})')
            await pg.close()
        # B10 (D-39): on laptop and desktop screens the masthead stays on one line: no menu label or tagline wraps.
        for w in (1180, 1280, 1366, 1440) if sizes else ():
            pg = await b.new_page(viewport={'width': w, 'height': 800})
            await pg.goto(url, wait_until='load')
            if brk == 'mastwrap':
                await pg.evaluate(BREAKS[brk])
            m = await pg.evaluate("""(() => ({hdr: document.querySelector('.hdr').getBoundingClientRect().height,
                brand: document.querySelector('.brand').getBoundingClientRect().height,
                tall: [...document.querySelectorAll('.top-nav > a, .nav-group > summary')].filter(e => e.getBoundingClientRect().height > 48).map(e => e.textContent.trim())}))()""")
            if m['hdr'] > 72 or m['brand'] > 44 or m['tall']:
                found.append(f"B10 masthead wraps at {w}px: height {m['hdr']:.0f}px, wrapped {m['tall'][:3] or 'tagline'}")
            await pg.close()
        # B17 (D-57): at every width the masthead's contents stay inside it, and an icon-only button still shows its icon.
        # B18 (D-58): high contrast leaves no pale panel behind.
        for w in (390, 700, 853, 1024, 1179) if sizes else ():
            pg = await b.new_page(viewport={'width': w, 'height': 800})
            await pg.goto(url, wait_until='load')
            if brk in ('mastspill', 'whitehigh'):
                await pg.evaluate(BREAKS[brk])
            spill = await pg.evaluate("""(() => { const h = document.querySelector('.site-header').getBoundingClientRect();
                return [...document.querySelectorAll('.hdr .brand, .hdr button, .hdr button svg')].filter(e => { const r = e.getBoundingClientRect();
                    if (getComputedStyle(e.closest('button') || e).display === 'none') return false;
                    return r.top < h.top - 1 || r.bottom > h.bottom + 1 || r.right > innerWidth + 1 || r.width < 12; })
                    .map(e => e.id || e.closest('button,a')?.id || String(e.className.baseVal ?? e.className)); })()""")
            if spill:
                found.append(f'B17 masthead at {w}px: these spill out or are empty: {spill[:4]}')
            if w == 1179:
                pale = await pg.evaluate("""(() => { document.documentElement.dataset.contrast = 'high';
                    return ['.site-header', '.hub-notice', '.ph-card', '.pb-drawer', '.section.alt', '.card'].filter(q => { const e = document.querySelector(q);
                        const c = e && getComputedStyle(e).backgroundColor.match(/[\\d.]+/g).map(Number);
                        return c && (c.length < 4 || c[3] > 0) && Math.max(c[0], c[1], c[2]) > 40; }); })()""")
                if pale:
                    found.append(f'B18 high contrast leaves a pale background on {pale}')
            await pg.close()
        # B19 (D-59): the heading row of a table sits above the first row, not on top of it.
        if sizes:
            pg = await b.new_page(viewport={'width': 1280, 'height': 900})
            await pg.goto(url, wait_until='load')
            if brk == 'tablehead':
                await pg.evaluate(BREAKS[brk])
            over = await pg.evaluate("""[...document.querySelectorAll('table')].filter(t => { const h = t.querySelector('thead th'), r = t.querySelector('tbody tr');
                return h && r && r.offsetHeight && h.getBoundingClientRect().bottom > r.getBoundingClientRect().top + 2; })
                .map(t => t.closest('section')?.id)""")
            if over:
                found.append(f'B19 table headings cover the first row in {over[:5]}')
            await pg.close()
        if brk in LAYOUT_BREAKS:
            await b.close()
            srv.shutdown()
            return found
        # The playbook inside the portal (D-29, D-32): no sideways scroll, no console errors, and the route tool answers.
        for w, h, name in sizes:
            pg = await b.new_page(viewport={'width': w, 'height': h})
            errs = []
            pg.on('console', lambda m, errs=errs: errs.append(m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e, errs=errs: errs.append(str(e)))
            await pg.goto(url, wait_until='load')
            if brk in PB_BREAKS:
                await pg.evaluate(BREAKS[brk])
            sw = await pg.evaluate('document.documentElement.scrollWidth')
            if sw > w:
                found.append(f'B5 playbook {name}: page is {sw}px wide on a {w}px screen (scrolls sideways)')
            if errs:
                found.append(f'B5 playbook {name}: console errors: {errs[:3]}')
            # B11 (D-44): no playbook table cell of three or more words is squeezed to one word a line; a wide table
            # scrolls in its frame instead. Short cells (a grade, "UK-wide") may be narrow, and a wide column may wrap normally.
            if name != 'desktop':
                thin = await pg.evaluate(CRUSHED_JS)
                if thin:
                    found.append(f'B11 playbook {name}: {len(thin)} table cells are one word a line, e.g. {thin[:2]}')
            if name == 'desktop':
                await pg.click('#tab-tool')
                for i, v in enumerate('nnnyn'):
                    await pg.check(f'input[name="rq{i}"][value="{v}"]')
                got = await pg.inner_text('#routeOut')
                if 'Go ahead with an approved tool' not in got:
                    found.append(f'B6 playbook route tool gave "{got[:60]}" for an approved-tool case')
            await pg.close()
        # B7 (D-30): axe-core finds no serious or critical WCAG 2.2 AA failure on either page, light or dark. Fails closed
        # if axe-core is not installed (CI installs the pinned version).
        if not AXE.exists():
            found.append('B7 axe-core is not installed: npm install --no-save axe-core@4.10.3')
        elif sizes:
            for page in ('index.html',):
                for theme in ('light', 'dark'):
                    pg = await b.new_page(viewport={'width': 1280, 'height': 900})
                    await pg.add_init_script(f"try {{ localStorage.setItem('paut.theme', '{theme}') }} catch (e) {{}}")
                    await pg.goto(url, wait_until='load')
                    if brk == 'contrast':
                        await pg.evaluate(BREAKS[brk])
                    await pg.evaluate(FLAT)
                    await pg.add_script_tag(path=str(AXE))
                    bad = await pg.evaluate(AXE_RUN)
                    unseen = await pg.evaluate(UNSEEN)
                    if unseen:
                        found.append(f'B7 {page} ({theme}): contrast could not be judged on {unseen}')
                    if bad:
                        found.append(f'B7 {page} ({theme}): accessibility failures {bad[:4]}')
                    await pg.close()
        if brk and brk not in VIEW_BREAKS:
            await b.close()
            srv.shutdown()
            return found
        # The page as a reader gets it: one view at a time (B12), search in plain words (B13), answers near the top (B14), axe (B15).
        async def fresh(w=1280, h=900):
            pg = await b.new_page(viewport={'width': w, 'height': h})
            await pg.goto(home, wait_until='load')
            if brk in VIEW_BREAKS:
                await pg.evaluate(BREAKS[brk])
            return pg
        SEEN = "[...document.querySelectorAll('main section[id], .pb-ch')].filter(e => e.getClientRects().length && e.id !== 'playbook' && !e.classList.contains('pb-part')).map(e => e.id)"
        if brk in (None, 'oneview'):
            pg = await fresh()
            ids = await pg.evaluate("[...new Set([...document.querySelectorAll('a[href^=\"#\"]')].map(a => a.getAttribute('href').slice(1)))].filter(x => x && x !== 'main')")
            lost, crowd = [], []
            for i in ids:
                await pg.evaluate("i => { location.hash = i }", i)
                await pg.wait_for_function("() => new Promise(r => setTimeout(() => r(true), 5))")
                if not await pg.evaluate("i => { const e = document.getElementById(i); return !!e && (e.getClientRects().length > 0 || (e.classList.contains('pb-part') && !!document.querySelector('.pb-tile[open]').getClientRects().length)) }", i):
                    lost.append(i)
                seen = await pg.evaluate(SEEN)
                if len(seen) > 1 and seen != ['top', 'questions', 'start-here']:
                    crowd.append((i, len(seen)))
            if lost:
                found.append(f'B12 {len(lost)} links land on something hidden, e.g. {lost[:4]}')
            if crowd:
                found.append(f'B12 more than one section shows after {len(crowd)} links, e.g. {crowd[:3]}')
            await pg.evaluate("location.hash = 'ch-value'"); await pg.wait_for_timeout(200)
            state = await pg.evaluate("[document.activeElement.id, Math.round(scrollY), document.title]")
            if state[0] != 'h-value' or state[1] > 5 or not state[2].startswith('Make every AI pound count'):
                found.append(f'B12 opening a chapter did not move focus, scroll and title to it: {state}')
            await pg.close()
        if brk in (None, 'plainsearch'):
            pg = await fresh()
            for q, want in ASK.items():
                await pg.fill('#homeSearch', q); await pg.wait_for_timeout(200)
                got = await pg.evaluate("[...document.querySelectorAll('#heroSearch .vs-list a')].slice(0, 3).map(a => a.getAttribute('href'))")
                if not any(g.startswith(x) for g in got for x in want):
                    found.append(f'B13 "{q}" found {got or "nothing"}, not {want}')
            await pg.close()
        if brk in (None, 'buried'):
            pg = await fresh(390, 844)
            far = await pg.evaluate("[Math.round(document.getElementById('homeSearch').getBoundingClientRect().bottom + scrollY), Math.round(document.getElementById('q-can-i').getBoundingClientRect().top + scrollY)]")
            if far[0] > 844 or far[1] > 2 * 844:
                found.append(f'B14 on a phone the search box ends at {far[0]}px (limit 844) and the first question starts at {far[1]}px (limit {2 * 844})')
            await pg.close()
        if brk in (None, 'landing'):
            for view in ('#playbook', '#ch-raiagents', '#tool-route', '#signals'):
                pg = await b.new_page(viewport={'width': 390, 'height': 844})
                if brk:
                    await pg.add_init_script(NUDGE)
                await pg.goto(home + view, wait_until='load'); await pg.wait_for_timeout(700)
                y = await pg.evaluate('Math.round(scrollY)')
                if y:
                    found.append(f'B16 {view} opens {y}px down the page, not at its top')
                await pg.close()
        if AXE.exists() and brk in (None, 'viewcontrast'):
            for w in (1280, 390):
                for theme in ('light', 'dark'):
                    for view in ('', '#ch-raiagents', '#tool-route', '#tool-triage', '#playbook', 'search'):
                        pg = await b.new_page(viewport={'width': w, 'height': 900})
                        await pg.add_init_script(f"try {{ localStorage.setItem('paut.theme', '{theme}') }} catch (e) {{}}")
                        await pg.goto(home + (view if view != 'search' else ''), wait_until='load')
                        if brk in VIEW_BREAKS:
                            await pg.evaluate(BREAKS[brk])
                        if view == 'search':
                            await pg.fill('#homeSearch', 'agent')
                        elif not view:
                            await pg.evaluate("document.querySelectorAll('.qa,.route-fold').forEach(d => { d.open = true })")
                        await pg.wait_for_timeout(250)
                        await pg.add_script_tag(path=str(AXE))
                        bad = await pg.evaluate(AXE_RUN)
                        wide = await pg.evaluate('document.documentElement.scrollWidth')
                        if bad or wide > w:
                            found.append(f'B15 {view or "home"} ({theme}, {w}px): {bad[:3] or f"{wide}px wide"}')
                        await pg.close()
        await b.close()
    srv.shutdown()
    return found


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--break', dest='brk', choices=sorted(BREAKS))
    a = ap.parse_args(argv)
    found = asyncio.run(run(a.brk))
    if a.brk:
        code = {'overflow': 'B1', 'consoleerror': 'B2', 'contact': 'B3', 'evidence': 'B4', 'route': 'B6', 'pboverflow': 'B5', 'contrast': 'B7', 'search': 'B8', 'menuescape': 'B9', 'mastwrap': 'B10', 'mastspill': 'B17', 'whitehigh': 'B18', 'tablehead': 'B19', 'tablecrush': 'B11',
                'oneview': 'B12', 'plainsearch': 'B13', 'buried': 'B14', 'viewcontrast': 'B15', 'landing': 'B16'}[a.brk]
        ok = any(x.startswith(code) for x in found)
        print(f'Vaccination {a.brk}: {"caught" if ok else "NOT CAUGHT"}')
        return 0 if ok else 1
    print('FAIL\n' + '\n'.join(found) if found else 'PASS: 19 browser checks at 3 widths')
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
