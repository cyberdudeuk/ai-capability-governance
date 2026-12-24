"""Vaccination tests: every static check passes on the real site and fails on a deliberate break.

Run: python -m unittest discover -s tests
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import check_site  # noqa: E402
import health  # noqa: E402

FILES = ['index.html', 'app.js', 'playbook.html', 'playbook.js', 'views.js', 'playbook.css', 'styles.css', 'theme.css', 'fonts', 'README.md', 'CHANGELOG.md', 'ACCESSIBILITY.md', 'SECURITY.md', 'CONTRIBUTING.md', 'LICENSE', 'data', '.github', 'docs', '.gitignore', 'CITATION.cff']


class Site(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        for f in FILES:
            src = ROOT / f
            if src.is_dir():
                shutil.copytree(src, self.tmp / f)
            elif src.exists():
                shutil.copy(src, self.tmp / f)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def edit(self, name, old, new):
        p = self.tmp / name
        t = p.read_text(encoding='utf-8')
        self.assertIn(old, t, f'vaccine anchor missing in {name}: {old[:50]}')
        p.write_text(t.replace(old, new, 1), encoding='utf-8')

    def fails_with(self, code):
        found = check_site.problems(self.tmp)
        self.assertTrue(any(x.startswith(code) for x in found), f'{code} did not fail: {found}')

    def test_the_real_site_passes(self):
        self.assertEqual(check_site.problems(ROOT), [])

    def test_S21_playbook_page_hand_edited(self):
        self.edit('index.html', 'Every part, every chapter</h2>', 'Every part, every chapter (edited)</h2>')
        self.fails_with('S21')

    def test_S21_playbook_data_changed_without_rebuild(self):
        p = self.tmp / 'data' / 'playbook.json'
        d = json.loads(p.read_text(encoding='utf-8'))
        d['chapters'][0]['title'] += ' (changed)'
        p.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
        self.fails_with('S21')

    def test_S22_internal_page_named(self):
        self.edit('index.html', '<h2 id="sec-h-pb">', '<h2 id="sec-h-pb">See the PMO portal ')
        self.fails_with('S22')

    def test_S22_former_office_name(self):
        self.edit('index.html', 'The same principles, whichever', 'Formerly the OCDO toolkit')
        self.fails_with('S22')

    def test_S22_conversation_provenance_is_banned(self):
        # D-40: a merged row ended "(Insight I21, Claude's reading)".
        self.edit('index.html', '<h2 id="sec-h-pb">', '<h2 id="sec-h-pb">(Insight I21, Claude’s reading) ')
        self.fails_with('S22')

    def test_S28_new_flag_on_unchanged_part(self):
        # D-43: Part 1 has no chapter new in this version, so a New flag on it is wrong.
        self.edit('index.html', '<details class="pb-dsec pb-p1"><summary>', '<details class="pb-dsec pb-p1"><summary><span class="pb-new">New</span>')
        self.fails_with('S28')

    def test_S28_missing_new_flag_on_changed_part(self):
        p = self.tmp / 'data' / 'playbook.json'
        d = json.loads(p.read_text(encoding='utf-8'))
        d['chapters'][0]['since'] = d['meta']['version']
        p.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
        self.fails_with('S28')

    def test_S23_withheld_chapter_without_reason(self):
        p = self.tmp / 'data' / 'playbook.json'
        d = json.loads(p.read_text(encoding='utf-8'))
        d['withheld'][0]['reason'] = ''
        p.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
        self.fails_with('S23')

    def test_S23_route_tool_links_nowhere(self):
        self.edit('playbook.js', "go: '#ch-registers'", "go: '#ch-nowhere'")
        self.fails_with('S23')

    def test_S24_masthead_repeats_old_name(self):
        self.edit('index.html', 'The same principles, whichever', 'Formerly the AI Capability Governance (formerly the Public AI Utility Toolkit)')
        self.fails_with('S24')

    def test_S25_second_portal_page_comes_back(self):
        (self.tmp / 'playbook.html').write_text('<!DOCTYPE html><title>x</title><article>a second portal</article>', encoding='utf-8')
        self.fails_with('S25')

    def test_S25_masthead_grows_past_eight_items(self):
        self.edit('index.html', '<a class="nav-cta"', '<details class="nav-group"><summary>a</summary></details><details class="nav-group"><summary>b</summary></details><details class="nav-group"><summary>c</summary></details><a class="nav-cta"')
        self.fails_with('S25')

    def test_S25_third_party_font(self):
        self.edit('styles.css', '/* Figtree', '@import url(https://fonts.googleapis.com/css2?family=Figtree);\n/* Figtree')
        self.fails_with('S25')

    def test_S19_doc_points_at_a_pending_pull_request(self):
        self.edit('docs/user-guide/advanced.md', 'function `certify`)', 'function `certify`, in pull request 18 until it merges)')
        self.fails_with('S19')

    def test_S1_email_on_page(self):
        self.edit('index.html', 'AI assurance lead (role, not a named person)', 'someone@example.gov.uk')
        self.fails_with('S1')

    def test_S3_page_out_of_step_with_register(self):
        p = self.tmp / 'data' / 'ai-data-governance-signals.json'
        d = json.loads(p.read_text(encoding='utf-8'))
        d['items'][0]['url'] += 'x'
        p.write_text(json.dumps(d), encoding='utf-8')
        self.fails_with('S3')

    def test_S5_versions_disagree(self):
        # Reads the current version, so a version bump does not break the test (D-16).
        import re
        p = self.tmp / 'index.html'
        t, n = re.subn(r'<span>Version [\d.]+</span>', '<span>Version 0.0.1</span>', p.read_text(encoding='utf-8'))
        self.assertEqual(n, 1)
        p.write_text(t, encoding='utf-8')
        self.fails_with('S5')

    def test_S6_nav_without_target(self):
        self.edit('index.html', '<a href="#signals">Signals</a>', '<a href="#nowhere">Signals</a>')
        self.fails_with('S6')

    def test_S7_missing_issue_form(self):
        (self.tmp / '.github' / 'ISSUE_TEMPLATE' / 'bug_report.yml').unlink()
        self.fails_with('S7')

    def test_S8_email_route_in_script(self):
        self.edit('app.js', "var repoUrl = 'https://github.com/' + PAUT_CONFIG.repo;", "var repoUrl = 'https://github.com/' + PAUT_CONFIG.repo; var x = 'mailto:';")
        self.fails_with('S8')

    def test_S9_old_address(self):
        self.edit('index.html', '<link rel="canonical" href="https://cyberdudeuk.github.io/ai-capability-governance/">', '<link rel="canonical" href="https://cyberdudeuk.github.io/">')
        self.fails_with('S9')

    def test_S10_persona_without_level(self):
        self.edit('index.html', '<article class="card" data-level="beginner"><span class="tag t-ok">Beginner</span>', '<article class="card">')
        self.fails_with('S10')

    def test_S10_task_without_level(self):
        self.edit('index.html', '<span class="tag t-ok">Beginner</span><h3>Decide how much human review my output needs</h3>', '<h3>Decide how much human review my output needs</h3>')
        self.fails_with('S10')

    def test_S11_readme_dead_link(self):
        (self.tmp / 'CHANGELOG.md').unlink()
        self.fails_with('S11')

    def test_S12_unlisted_workflow(self):
        (self.tmp / '.github' / 'workflows' / 'extra.yml').write_text('name: x\n', encoding='utf-8')
        self.fails_with('S12')


    def test_S13_unpinned_pages_action(self):
        # Matches whatever commit the action is pinned to, so a Dependabot update does not break the test (D-14).
        import re
        p = self.tmp / '.github' / 'workflows' / 'pages.yml'
        t, n = re.subn(r'actions/deploy-pages@[0-9a-f]{40}', 'actions/deploy-pages@v4', p.read_text(encoding='utf-8'))
        self.assertEqual(n, 1)
        p.write_text(t, encoding='utf-8')
        self.fails_with('S13')

    def test_S16_duplicate_pin(self):
        p = self.tmp / 'requirements.txt'
        p.write_text((ROOT / 'requirements.txt').read_text(encoding='utf-8') + 'PyYAML==6.0.1\n', encoding='utf-8')
        self.fails_with('S16')

    def test_S17_duplicate_step(self):
        import re
        p = self.tmp / '.github' / 'workflows' / 'pages.yml'
        t = p.read_text(encoding='utf-8')
        line = re.search(r'      - uses: actions/configure-pages@[^\n]+\n', t).group(0)
        p.write_text(t.replace(line, line + line, 1), encoding='utf-8')
        self.fails_with('S17')


    def test_S18_cache_not_ignored(self):
        p = self.tmp / '.gitignore'
        p.write_text(p.read_text(encoding='utf-8').replace('__pycache__/\n', ''), encoding='utf-8')
        self.fails_with('S18')

    def test_S18_cache_tracked(self):
        import subprocess
        for a in (['init', '-q'], ['add', '-A']):
            subprocess.run(['git', '-C', str(self.tmp)] + a, check=True)
        d = self.tmp / 'tools' / '__pycache__'
        d.mkdir(parents=True)
        (d / 'x.cpython-313.pyc').write_bytes(b'\0')
        subprocess.run(['git', '-C', str(self.tmp), 'add', '-f', str(d / 'x.cpython-313.pyc')], check=True)
        self.fails_with('S18')

    def test_S5_citation_version_behind(self):
        # D-19: CITATION.cff left a release behind.
        import re
        p = self.tmp / 'CITATION.cff'
        p.write_text(re.sub(r'^version: .*$', 'version: 0.0.1', p.read_text(encoding='utf-8'), flags=re.M), encoding='utf-8')
        self.fails_with('S5')

    def test_S20_static_copy_out_of_step(self):
        # D-19: a resource changed in app.js but not in the no-JavaScript copy.
        self.edit('app.js', '"t":"Data (Use and Access) Act 2025"', '"t":"Data (Use and Access) Act 2025 (edited)"')
        self.fails_with('S20')

    def test_S20_static_glossary_out_of_step(self):
        self.edit('app.js', '["Meaningful human involvement",', '["Meaningful human involvement (edited)",')
        self.fails_with('S20')

    def test_S4_evidence_label_out_of_step(self):
        # D-22: a signal read from its primary source must not be shown as search-indexed text.
        import json
        p = self.tmp / 'data' / 'ai-data-governance-signals.json'
        d = json.loads(p.read_text(encoding='utf-8'))
        d['items'][-1]['evidence'] = 'something else'
        p.write_text(json.dumps(d), encoding='utf-8')
        self.fails_with('S4')

    def test_S26_own_content_back_under_ogl(self):
        self.edit('README.md', '[![Content: CC BY 4.0]', '[![Content: OGL v3.0](https://img.shields.io/badge/content-OGL%20v3.0-blue)] [![x]')
        self.fails_with('S26')

    def test_S27_hand_typed_source_count_goes_stale(self):
        self.edit('index.html', '<p class="lede">69 curated sources', '<p class="lede">68 curated sources')
        self.fails_with('S27')

    def test_S27_changelog_history_is_exempt(self):
        self.assertFalse([x for x in check_site.problems(ROOT) if x.startswith('S27')])
        self.assertIn('automated check of all 68', (ROOT / 'index.html').read_text(encoding='utf-8'))

    def edit_question(self, **change):
        p = self.tmp / 'data' / 'questions.json'
        d = json.loads(p.read_text(encoding='utf-8'))
        d['groups'][0]['items'][0].update(change)
        p.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
        self.fails_with('S29')

    def test_S29_answer_too_long(self):
        self.edit_question(a='word ' * 66)

    def test_S29_no_next_step(self):
        self.edit_question(go=[])

    def test_S29_unofficial_source(self):
        self.edit_question(src=[['https://example.com/blog', 'A blog']])

    def test_S30_script_not_published(self):
        self.edit('.github/workflows/pages.yml', 'playbook.js views.js data', 'playbook.js data')
        self.fails_with('S30')

    def test_S30_script_not_syntax_checked(self):
        self.edit('.github/workflows/checks.yml', ' && node --check views.js', '')
        self.fails_with('S30')

    def test_S33_stylesheet_not_published(self):
        self.edit('.github/workflows/pages.yml', 'styles.css theme.css', 'styles.css')
        self.fails_with('S33')

    def test_S35_label_runs_into_text(self):
        self.edit('index.html', '</strong>: ', '</strong>')
        self.fails_with('S35')

    def test_S34_not_official_notice_removed(self):
        self.edit('index.html', 'not an official government service', 'a helpful service')
        self.fails_with('S34')

    def edit_json(self, name, fn):
        p = self.tmp / 'data' / name
        d = json.loads(p.read_text(encoding='utf-8'))
        fn(d)
        p.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')

    def test_S26_metadata_states_another_licence(self):
        self.edit('index.html', '"license": "https://creativecommons.org/licenses/by/4.0/"', '"license": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"')
        self.fails_with('S26')

    def test_S31_new_signal_links_to_a_profile(self):
        self.edit_json('ai-data-governance-signals.json', lambda d: d['items'][-1].update(url='https://www.linkedin.com/in/someone/'))
        self.fails_with('S31')

    def test_S31_held_signal_published(self):
        self.edit_json('signals-public.json', lambda d: d['held'].update({'S66': 'test'}))
        self.fails_with('S31')

    def test_S31_signal_published_without_a_decision(self):
        self.edit_json('signals-public.json', lambda d: d['primary'].pop('S66'))
        self.fails_with('S31')

    def test_S32_final_guidance_called_a_draft(self):
        self.edit('app.js', 'Final version for the 2025 Act', 'draft guidance under consultation')
        self.fails_with('S32')

    def test_S14_truncated_licence(self):
        self.edit('LICENSE', 'Copyright (c) 2026 cyberdudeuk and contributors', 'Copyright (c) 2026 Em')
        self.fails_with('S14')


    def test_S15_signals_section_edited_by_hand(self):
        self.edit('index.html', 'What practitioners and regulators are saying</h2>', 'Hand-edited</h2>')
        self.fails_with('S15')


class Links(unittest.TestCase):
    def test_classification(self):
        import check_links
        self.assertEqual(check_links.classify('https://a/x', '200', 'https://a/x/'), 'ok')
        self.assertEqual(check_links.classify('https://a/x', '404', 'https://a/x'), 'broken')
        self.assertEqual(check_links.classify('https://a/x', '000', 'https://a/x'), 'broken')
        self.assertEqual(check_links.classify('https://a/x', '403', 'https://a/x'), 'blocked')
        self.assertEqual(check_links.classify('https://a/x', '200', 'https://b/y'), 'moved')
        self.assertEqual(check_links.classify('https://a/', '200', 'https://a/docs/intro'), 'ok')
        self.assertEqual(check_links.classify('https://a/', '200', 'https://b/'), 'moved')

    def test_finds_every_resource_link(self):
        # Counts from the data, not a literal, so adding a resource does not break the test (D-16, D-19).
        import check_links
        import build_static
        d = build_static.data((ROOT / 'app.js').read_text(encoding='utf-8'))[0]
        self.assertEqual(len(check_links.links((ROOT / 'index.html').read_text(encoding='utf-8'))), len(d['resources']))

    def test_retry_before_broken(self):
        # D-21: a timeout followed by a good answer is ok; two timeouts are broken.
        import check_links
        answers = iter([('u', '000', 'u', None), ('u', '200', 'u', None)])
        real = check_links._probe
        check_links._probe = lambda url: next(answers)
        try:
            self.assertEqual(check_links.probe('u')[1], '200')
            answers = iter([('u', '000', 'u', None), ('u', '000', 'u', None)])
            self.assertEqual(check_links.probe('u')[1], '000')
        finally:
            check_links._probe = real

    def test_withdrawal_notice(self):
        # D-20: GOV.UK's withdrawn banner, as served for the Generative AI Framework for HMG.
        import check_links
        page = '<div class="gem-c-notice"><h2>This publication was withdrawn on 10 February 2025</h2><p>This guidance document has been superseded by the new AI Playbook.</p></div>'
        self.assertIn('withdrawn on 10 February 2025', check_links.withdrawal_notice(page))
        self.assertIsNone(check_links.withdrawal_notice('<h1>AI Playbook for the UK Government</h1><p>Updated 10 February 2025</p>'))


class Sync(unittest.TestCase):
    ITEM = {'id': 'S90', 'title': 't', 'url': 'https://www.gov.uk/x', 'relevance': "BOT's register"}

    def run_sync(self, item=None, **screen):
        import sync_signals
        base = {'held': {}, 'primary': {}, 'publishedBeforeScreen': [], 'published': []}
        return sync_signals.public({'items': [{**self.ITEM, **(item or {})}]}, {**base, **screen})

    def test_new_signal_waits_for_a_decision(self):
        out, waiting = self.run_sync()
        self.assertEqual((out['items'], waiting), ([], ['S90']))

    def test_decided_signal_is_published_without_the_internal_name(self):
        out, waiting = self.run_sync(published=['S90'])
        self.assertEqual(waiting, [])
        self.assertEqual(out['items'][0]['relevance'], "this toolkit's register")

    def test_profile_email_and_plain_http_are_refused(self):
        for bad in ({'url': 'https://www.linkedin.com/in/x'}, {'title': 'write to a@b.example'}, {'url': 'http://x.example'}, {'phone': '1'}):
            with self.assertRaises(ValueError):
                self.run_sync(bad, published=['S90'])


class Health(unittest.TestCase):
    HTML = '<meta name="next-review" content="2027-02-08">'

    def test_healthy(self):
        import datetime as dt
        self.assertEqual(health.problems(self.HTML, {'scanned': '2026-11-08', 'pending': []}, dt.date(2026, 11, 10)), [])

    def test_negative_review_past_and_stale_signals(self):
        import datetime as dt
        p = health.problems(self.HTML, {'scanned': '2026-11-08', 'pending': [{}]}, dt.date(2027, 2, 9))
        self.assertTrue(any('review was due' in x for x in p))
        self.assertTrue(any('last scanned' in x for x in p))
        self.assertTrue(any('pending' in x for x in p))

    def test_old_unconfirmed_note_is_flagged(self):
        # D-54: the ICO published while the site still said "not confirmed as published by 19 Oct 2026".
        import datetime as dt
        html = self.HTML + 'final version not confirmed as published by 19 Oct 2026'
        s = {'scanned': '2027-01-20', 'pending': []}
        self.assertFalse(any('not confirmed' in x for x in health.problems(html, s, dt.date(2027, 1, 10))))
        self.assertTrue(any('not confirmed' in x for x in health.problems(html, s, dt.date(2027, 1, 20))))

    def test_one_missed_weekly_scan_is_flagged(self):
        # D-46: on 23 November the copy was 14 days old and the 14-day limit did not fire.
        import datetime as dt
        self.assertEqual(health.problems(self.HTML, {'scanned': '2026-11-09', 'pending': []}, dt.date(2026, 11, 17)), [])
        p = health.problems(self.HTML, {'scanned': '2026-11-09', 'pending': []}, dt.date(2026, 11, 18))
        self.assertTrue(any('last scanned' in x for x in p))


if __name__ == '__main__':
    unittest.main()
