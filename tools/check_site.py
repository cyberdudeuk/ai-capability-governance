#!/usr/bin/env python3
"""Static checks for AI Capability Governance and Implementation. Each check names the defect it guards against
(docs/defect-register.md). tests/test_site.py proves every check fails on a deliberate break.

Run: python3 tools/check_site.py [root]   (exit 1 on any failure)
"""
import html as htmllib
import json
import re
import sys
from pathlib import Path

SITE_URL = 'https://cyberdudeuk.github.io/ai-capability-governance/'
REPO = 'cyberdudeuk/ai-capability-governance'
EXPECTED_WORKFLOWS = {'pages.yml', 'checks.yml', 'release.yml', 'triage.yml', 'digest.yml', 'labels.yml', 'codeql.yml', 'scorecard.yml', 'dependency-review.yml', 'artefacts.yml'}
LEVELS = ('beginner', 'intermediate', 'advanced')
EMAIL = re.compile(r'[\w.+-]+@[A-Za-z][\w-]*(\.[\w-]+)*\.[A-Za-z]{2,}\b')



def check_count():
    """How many distinct S-numbered checks this file runs, counted from their messages, not typed by hand."""
    src = Path(__file__).read_text(encoding='utf-8')
    return len(set(re.findall(r"f?'S(\d+) ", src)))

def problems(root):
    root = Path(root)
    s = (root / 'index.html').read_text(encoding='utf-8')
    js = (root / 'app.js').read_text(encoding='utf-8')
    readme = (root / 'README.md').read_text(encoding='utf-8')
    d = json.loads((root / 'data' / 'ai-data-governance-signals.json').read_text(encoding='utf-8'))
    out = []

    def check(ok, msg):
        if not ok:
            out.append(msg)

    # S1 (D-01, 2026-11-08): the worked metadata example published two addresses. Contact is by form only.
    check(not EMAIL.search(s), 'S1 email address in index.html (contact is form only)')
    check(not EMAIL.search(readme.replace('noreply@anthropic.com', '')), 'S1 email address in README.md')
    # S2, S3, S4 (D-02): every signal shown has its author, source link and evidence label, in step with the register.
    ids = [i['id'] for i in d['items']]
    check(len(ids) == len(set(ids)), 'S2 duplicate signal ids')
    for i in d['items']:
        for f in ('title', 'who', 'org', 'url', 'summary', 'caution'):
            check(bool(i.get(f)), f"S2 {i['id']} missing {f}")
        check(htmllib.escape(i['url']) in s, f"S3 {i['id']} source link not on the page (page out of step with register)")
    import build_signals
    for label in {build_signals.evidence(i) for i in d['items']}:
        want = sum(1 for i in d['items'] if build_signals.evidence(i) == label)
        check(s.count('evidence: ' + build_signals.e(label)) == want, f'S4 evidence label "{label}" count does not match register')
    # S5 (D-03): version strings agree across the page, JSON-LD, footer and app.js metadata.
    vers = (set(re.findall(r'<meta name="version" content="([\d.]+)"', s)) | set(re.findall(r'"version": "([\d.]+)"', s))
            | set(re.findall(r'<span>Version ([\d.]+)</span>', s)) | set(re.findall(r'"meta":\{"version":"([\d.]+)"', js)))
    # D-19: CITATION.cff stayed at 3.0.0 after 3.0.1 shipped, because S5 did not look at it or the README.
    cff = root / 'CITATION.cff'
    if cff.exists():
        vers |= set(re.findall(r'^version: ([\d.]+)', cff.read_text(encoding='utf-8'), re.M))
    vers |= set(re.findall(r'badge/version-([\d.]+)-', readme)) | set(re.findall(r'\| \*\*Version\*\* \| ([\d.]+),', readme))
    check(len(vers) == 1, f'S5 version strings disagree: {sorted(vers)}')
    # S20 (D-19): the no-JavaScript copies of the toolkit cards and resource table match the data in app.js.
    import build_static
    check(build_static.build(s, js) == s, 'S20 index.html is out of step with app.js: run python3 tools/build_static.py')
    # S6: every in-page navigation link has a target.
    nav = re.findall(r'<nav class="top-nav"[^>]*>(.*?)</nav>', s, re.S)
    check(bool(nav), 'S6 primary navigation not found')
    for m in re.finditer(r'href="#([\w-]+)"', nav[0] if nav else ''):
        check(f'id="{m.group(1)}"' in s, f'S6 nav link #{m.group(1)} has no target')
    # S7 (D-04): the contact links pointed at issue forms that did not exist. Every form linked must exist.
    for t in sorted(set(re.findall(r'issues/new\?template=([\w.-]+\.yml)', s + js + readme))):
        check((root / '.github' / 'ISSUE_TEMPLATE' / t).exists(), f'S7 linked issue form .github/ISSUE_TEMPLATE/{t} does not exist')
    # S8 (D-01): no email route in the script: no mailto and no mailbox setting.
    check('mailto:' not in js and 'mailbox' not in js.lower(), 'S8 app.js still has an email route (mailto or mailbox)')
    # S9 (D-05): after the rename, every self-reference uses the new address and repository.
    for pat in (r'<link rel="canonical" href="([^"]+)"', r'<meta property="og:url" content="([^"]+)"', r'"url": "(https://cyberdudeuk[^"]+)"'):
        found = re.findall(pat, s)
        check(found and all(u == SITE_URL for u in found), f'S9 {pat[:30]}… is not {SITE_URL}: {found}')
    for text, name in ((s, 'index.html'), (js, 'app.js'), (readme, 'README.md')):
        check('cyberdudeuk/cyberdudeuk.github.io' not in text, f'S9 {name} still names the old repository')
    check(f"repo: '{REPO}'" in js, 'S9 app.js PAUT_CONFIG.repo is not the new repository')
    # S10 (D-06): every persona has a level and a journey; every common task has a level.
    grid = re.search(r'<div class="grid g3" id="personaGrid">(.*?)</div>\n\s*</div></details>', s, re.S)
    check(bool(grid), 'S10 persona grid not found')
    cards = re.findall(r'<article class="card"[^>]*>.*?</article>', grid.group(1) if grid else '', re.S)
    check(len(cards) >= 6, f'S10 expected at least 6 personas, found {len(cards)}')
    for c in cards:
        title = re.search(r'<h3>(.*?)</h3>', c)
        t = title.group(1) if title else '?'
        check(re.search(r'data-level="(%s)"' % '|'.join(LEVELS), c) is not None, f'S10 persona "{t}" has no level')
        check('Journey:' in c, f'S10 persona "{t}" has no journey')
        for h in re.findall(r'href="#([\w-]+)"', c):
            check(f'id="{h}"' in s, f'S10 persona "{t}" links to #{h}, which does not exist')
    tasks = re.search(r'<h3 id="commonTasks">Common tasks</h3>\s*<div class="grid g3">(.*?)</div>\s*<div class="callout warn"', s, re.S)
    check(bool(tasks), 'S10 common tasks not found')
    for c in re.findall(r'<a class="card card--link".*?</a>', tasks.group(1) if tasks else '', re.S):
        check(re.search(r'>(Beginner|Intermediate|Advanced)<', c) is not None, 'S10 a common task has no level')
    # S11 (D-07): README pointed to CHANGELOG.md and ACCESSIBILITY.md, which did not exist. Every local link must resolve.
    for link in re.findall(r'\]\((?!https?:|#|mailto:)([^)#\s]+)', readme):
        check((root / link).exists(), f'S11 README links to {link}, which does not exist')
    check(all(f'## {lvl.capitalize()}' in readme for lvl in LEVELS), 'S11 README lacks a Beginner, Intermediate or Advanced section')
    # S13 (D-09): the inherited Pages workflow used actions by moving tag and published the whole repository.
    pw = root / '.github' / 'workflows' / 'pages.yml'
    if pw.exists():
        t = pw.read_text(encoding='utf-8')
        for u in re.findall(r'uses:\s*(\S+)', t):
            check(re.search(r'@[0-9a-f]{40}$', u) is not None, f'S13 pages.yml action not pinned to a full commit: {u}')
        check('path: _site' in t and 'python tools/check_site.py' in t, 'S13 pages.yml must check first and publish only _site')
    # S15 (D-13): the Signals section was written by a one-off script, so a weekly update could drift from the register.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_signals
    check(build_signals.rebuilt(s, d) == s, 'S15 Signals section is out of step with the register: run python3 tools/build_signals.py')
    # S14 (D-12): the licence named its holder as "Em", cut off.
    lic = (root / 'LICENSE').read_text(encoding='utf-8')
    m = re.search(r'Copyright \(c\) \d{4} (.+)', lic)
    check(m is not None and len(m.group(1).strip()) >= 4, 'S14 LICENSE copyright holder is missing or cut off')
    # S26 (D-35): a personal project, so its own content is CC BY 4.0; the Open Government Licence applies only to the
    # Crown copyright material it quotes.
    own = {f: (root / f).read_text(encoding='utf-8') for f in ('README.md', 'index.html', 'app.js', 'publiccode.yml') if (root / f).exists()}
    check(all('Open Government Licence v3.0 (content)' not in t and 'OGL-UK-3.0' not in t and 'content-OGL' not in t for t in own.values())
          and 'CC BY 4.0' in own.get('README.md', ''), 'S26 own content must be CC BY 4.0, not the Open Government Licence (a personal project)')
    # S16 (D-14): on the launchpad, Dependabot pull requests merged one after another left two pins per package and
    # pip refused to install. One pin per package.
    req = root / 'requirements.txt'
    if req.exists():
        names = [re.split(r'[=<>~!\[ ]', l.strip())[0].lower() for l in req.read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')]
        check(len(names) == len(set(names)), f'S16 requirements.txt pins a package more than once: {sorted({n for n in names if names.count(n) > 1})}')
    # S17 (D-14): the same merges left two copies of the Pages configure and upload steps. One use of an action per job.
    for w in sorted((root / '.github' / 'workflows').glob('*.y*ml')):
        for job in re.split(r'\n  [\w-]+:\n', w.read_text(encoding='utf-8')):
            uses = re.findall(r'uses:\s*([^@\s]+)@', job)
            dup = sorted({u for u in uses if uses.count(u) > 1})
            check(not dup, f'S17 {w.name}: the same action is used twice in one job: {dup}')
    # S18 (D-17): compiled Python caches were committed from 3.0.0 on, and merges conflicted on binary .pyc files.
    # The ignore file must cover them, and git must track none.
    gi = root / '.gitignore'
    ignored = gi.read_text(encoding='utf-8').split() if gi.exists() else []
    check('__pycache__/' in ignored and '*.py[cod]' in ignored, 'S18 .gitignore must list __pycache__/ and *.py[cod]')
    if (root / '.git').exists():
        import subprocess
        tracked = subprocess.run(['git', '-C', str(root), 'ls-files'], capture_output=True, text=True).stdout.split('\n')
        caches = [f for f in tracked if '__pycache__/' in f or f.endswith(('.pyc', '.pyo'))]
        check(not caches, f'S18 git tracks compiled Python caches: {caches[:3]}')
    # S19 (D-18, 2026-11-13): the advanced guide pointed at code "in pull request 18 until it merges"; the pull request
    # merged and the guide went stale. Published docs link to code on main, never to a pending pull request.
    for md in sorted((root / 'docs').rglob('*.md')):
        if md.name == 'defect-register.md':  # records the defect, so it quotes the wording
            continue
        t = md.read_text(encoding='utf-8')
        check(re.search(r'until (it|this|that) (merges|is merged)', t, re.I) is None,
              f'S19 {md.relative_to(root)} refers to a pull request "until it merges"; link to the code on main instead')
    # S21 (D-25, 2026-11-18): the playbook page is generated from data/playbook.json. A hand edit, or a data change
    # without a rebuild, would publish content that the classification record does not describe.
    pb = root / 'playbook.html'
    pbd_path = root / 'data' / 'playbook.json'
    if pbd_path.exists():
        import build_playbook
        for path, want in build_playbook.outputs(root).items():
            check(path.exists() and path.read_text(encoding='utf-8') == want,
                  f'S21 {path.name} is out of step with data/playbook.json: run python3 tools/build_playbook.py')
        pbd = json.loads(pbd_path.read_text(encoding='utf-8'))
        # S23 (D-27): every chapter is classified exactly once, every withheld chapter has a reason, and every link the
        # drawer, the map and the route tool make lands on something that exists.
        ids = [c['id'] for c in pbd['chapters']]
        wids = [w['id'] for w in pbd['withheld']]
        check(len(ids) == len(set(ids)), 'S23 a playbook chapter appears twice')
        check(not set(ids) & set(wids), f'S23 chapters both published and withheld: {sorted(set(ids) & set(wids))}')
        check(all(len(w.get('reason', '')) >= 20 for w in pbd['withheld']), 'S23 a withheld chapter has no reason')
        check(sorted(ids) == sorted(c for p in pbd['parts'] for c in p['chapters']), 'S23 parts and chapters disagree')
        check(pbd['meta']['version'] == re.search(r'<meta name="version" content="([^"]+)"', s).group(1),
              'S23 playbook version differs from the site version')
        # Since 3.3.0 the playbook is part of index.html (D-32): every link in the page and every route-tool target lands.
        targets = set(re.findall(r'id="([\w-]+)"', s))
        pjs = (root / 'playbook.js').read_text(encoding='utf-8') if (root / 'playbook.js').exists() else ''
        for h in sorted(set(re.findall(r'href="#([\w-]+)"', s)) | set(re.findall(r"go: '#([\w-]+)'", pjs))):
            check(h in targets, f'S23 the portal links to #{h}, which does not exist')
        check('id="playbook"' in s, 'S23 the portal has no playbook section')
    # S25 (D-32, 2026-11-18): the playbook was first published as a second page with its own shell, so the site was two
    # portals side by side. One portal: playbook.html only redirects into it, the portal loads the playbook script and
    # styles, the masthead keeps at most eight top-level items (grouped menus, never wider than the screen), and the
    # typeface is self-hosted (no third-party font request).
    if pb.exists():
        ph = pb.read_text(encoding='utf-8')
        check('url=index.html#playbook' in ph and '<article' not in ph and len(ph) < 2000, 'S25 playbook.html must only redirect into the portal')
    check('<script src="playbook.js" defer></script>' in s and 'href="playbook.css"' in s, 'S25 the portal does not load playbook.js and playbook.css')
    navm = re.search(r'<nav class="top-nav"[^>]*>(.*?)</nav>', s, re.S)
    top = len(re.findall(r'<details class="nav-group', navm.group(1))) + len(re.findall(r'<a class="nav-cta"', navm.group(1))) if navm else 99
    check(top <= 8, f'S25 the masthead has {top} top-level items; group them so it never overflows')
    for name in ('index.html', 'styles.css', 'playbook.css'):
        f = root / name
        if f.exists():
            check(re.search(r'fonts\.(googleapis|gstatic)\.com|use\.typekit', f.read_text(encoding='utf-8')) is None, f'S25 {name} requests a third-party font')
    check((root / 'fonts' / 'OFL.txt').exists(), 'S25 the self-hosted typeface has no licence file (fonts/OFL.txt)')
    # S22 (D-26, 2026-11-18): the source of the playbook is an internal toolkit. No published file may name an
    # internal page, the former office name, the team, or carry an email address.
    banned = re.compile(r'\bOCDO\b|Office of the Chief Data Officer|Data Management Team|Work IQ|Private Office|\bPMO\b|Claude Portal|\.dc\.html|\(Insight I\d+|Claude’s reading|the chat’s own|RAIDU oversight chat|\bthis build\b', re.I)
    # D-40 (2026-11-22): a RAIDU risk row carried its conversation provenance ("the chat's own warning. (Insight I21,
    # Claude's reading)") into the published playbook. Conversation and build provenance is now banned too.
    for name in ('index.html', 'playbook.html', 'app.js', 'playbook.js', 'views.js', 'data/questions.json', 'data/playbook.json', 'data/playbook-taxonomy.jsonld', 'README.md'):
        f = root / name
        if f.exists():
            t = f.read_text(encoding='utf-8')
            m = banned.search(t) or (EMAIL.search(t) if name.startswith(('playbook', 'data/playbook')) else None)
            check(m is None, f'S22 {name} contains withheld or internal wording: {m.group(0) if m else ""}')
    # S24 (D-28, 2026-11-18): the masthead read "Formerly the AI Capability Governance and Implementation (formerly
    # the Public AI Utility Toolkit)" - the old name was pasted into itself. The brand line names the old name once.
    bm = re.search(r'class="brand".*?<small>(.*?)</small>', s, re.S)
    check(bm is not None and bm.group(1).lower().count('formerly') <= 1, 'S24 the masthead brand line repeats "formerly"')
    # S28 (D-43, 2026-11-22): every playbook part carried a hard-coded New flag, so the drawer never said what changed.
    # A part is flagged New exactly when it holds a chapter whose "since" is the current version.
    pbj = root / 'data' / 'playbook.json'
    if pbj.exists():
        pd = json.loads(pbj.read_text(encoding='utf-8'))
        fresh = {x['id'] for x in pd['chapters'] if x.get('since') == pd['meta']['version']}
        for i, part in enumerate(pd['parts'], 1):
            m = re.search(rf'<details class="pb-dsec pb-p{i}"><summary>(.*?)</summary>', s, re.S)
            want = any(x in fresh for x in part['chapters'])
            check(m is not None and ('class="pb-new"' in m.group(1)) == want,
                  f'S28 part {i} New flag does not match its chapters (expected {"a flag" if want else "none"})')
    # S29 (D-48, 2026-12-24): the front-page questions are the first thing a new reader meets. Each has a short answer, a
    # next step, and any source is an official one. S21 keeps the page in step with the file; S23 checks every next step lands.
    qf = root / 'data' / 'questions.json'
    check(qf.exists(), 'S29 data/questions.json is missing')
    if qf.exists():
        qs = [i for g in json.loads(qf.read_text(encoding='utf-8'))['groups'] for i in g['items']]
        check(len({i['id'] for i in qs}) == len(qs), 'S29 duplicate question ids')
        for i in qs:
            n = len(i['a'].split())
            check(n <= 65, f"S29 {i['id']} answer is {n} words; keep it to 65 or fewer")
            check(bool(i.get('go')), f"S29 {i['id']} has no next step")
            for u, _t in i.get('src', []):
                check(re.match(r'https://(www\.gov\.uk|ai\.gov\.uk|ico\.org\.uk|www\.legislation\.gov\.uk|www\.ncsc\.gov\.uk)/', u) is not None,
                      f"S29 {i['id']} source is not an official one: {u}")
    # S30 (D-47): a script the page loads must be published and syntax-checked, or the site breaks only once it is live.
    for js_name in re.findall(r'<script src="([\w.-]+\.js)" defer>', s):
        for wf in ('pages.yml', 'checks.yml'):
            f = root / '.github' / 'workflows' / wf
            if f.exists():
                t = f.read_text(encoding='utf-8')
                check(f'node --check {js_name}' in t, f'S30 {wf} does not syntax-check {js_name}')
                if wf == 'pages.yml':
                    cp = re.search(r'cp -r (.+?) _site/', t)
                    check(cp is not None and js_name in cp.group(1).split(), f'S30 pages.yml does not publish {js_name}')
    # S33 (ADR 0003): a stylesheet the page loads must be published too, or the live site loses its design silently.
    pages = (root / '.github' / 'workflows' / 'pages.yml').read_text(encoding='utf-8')
    copied = re.search(r'cp -r (.+?) _site/', pages)
    for css in re.findall(r'<link rel="stylesheet" href="([\w.-]+\.css)">', s):
        check((root / css).exists(), f'S33 {css} is linked but missing')
        check(copied is not None and css in copied.group(1).split(), f'S33 pages.yml does not publish {css}')
    # S35 (D-60): a bold label never runs straight into the next word.
    check(not re.search(r'</strong>[A-Za-z(]', s), 'S35 a bold label runs into the word after it')
    # S34 (ADR 0003): the portal wears the Hub's look, so the line saying it is not official must stay above the content.
    notice = re.search(r'<p class="hub-notice">(.*?)</p>', s, re.S)
    check(notice is not None and 'not an official government service' in notice.group(1) and notice.start() < s.find('<main'),
          'S34 the notice that this is not an official service is missing')
    ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    check(ld is not None and json.loads(ld.group(1)).get('license') == 'https://creativecommons.org/licenses/by/4.0/',
          'S26 the page metadata must state CC BY 4.0 (D-56)')
    # S31 (D-53): a new signal links to the thing itself, not to somebody's profile, and a held one is not on the page.
    screen = json.loads((root / 'data' / 'signals-public.json').read_text(encoding='utf-8'))
    old = set(screen['publishedBeforeScreen'])
    for i in d['items']:
        check('linkedin.com/in/' not in i['url'], f"S31 {i['id']} links to a personal profile")
        check(i['id'] not in screen['held'], f"S31 {i['id']} is held back but is in the public register")
        check(i['id'] in old or i['id'] in screen['primary'] or i['id'] in screen['published'], f"S31 {i['id']} was published without a decision")
    check('BOT' not in s[s.find('<section id="signals"'):].split('</section>')[0], 'S31 the Signals section uses an internal name')
    # S32 (D-54): the ICO's guidance on automated decisions is final. Calling it a draft misstates what binds readers now.
    for f in ('index.html', 'app.js', 'data/playbook.json'):
        t = (root / f).read_text(encoding='utf-8')
        check(re.search(r'ADM guidance is still a draft|Draft ICO guidance explains|draft guidance under consultation', t) is None,
              f'S32 {f} calls the final ICO guidance on automated decisions a draft')
    # S27 (D-38, 2026-11-20): four hand-typed counts said 68 sources while the library held 69 and the generated hero
    # said 69. Every prose count of sources must equal the resources in app.js. Change-log rows are history and exempt.
    n_res = len(build_static.data(js)[0]['resources'])
    live = re.sub(r'<tr><td>\d+\.\d+\.\d+</td>.*?</tr>', '', s, flags=re.S)
    stale = sorted({m.group(0) for m in re.finditer(r'\b(\d+) (?:tiered|curated|indexed) (?:guidance )?(?:sources|laws|resources)', live)
                    if int(m.group(1)) != n_res})
    check(not stale, f'S27 source counts disagree with the {n_res} resources in app.js: {stale}')
    # S12: the workflow inventory matches the files.
    wf = {p.name for p in (root / '.github' / 'workflows').glob('*.y*ml')} if (root / '.github' / 'workflows').exists() else set()
    check(wf == EXPECTED_WORKFLOWS, f'S12 workflows differ from the inventory: {sorted(wf ^ EXPECTED_WORKFLOWS)}')
    return out


def main(argv=None):
    root = (argv or sys.argv[1:] or ['.'])[0]
    p = problems(root)
    n = len(json.loads((Path(root) / 'data' / 'ai-data-governance-signals.json').read_text(encoding='utf-8'))['items'])
    print('FAIL\n' + '\n'.join(p) if p else f'PASS: {check_count()} checks, {n} signals')
    return 1 if p else 0


if __name__ == '__main__':
    sys.exit(main())
