# AI Capability Governance and Implementation

[![Version](https://img.shields.io/badge/version-3.5.1-1b41d8)](CHANGELOG.md)
[![Checks](https://github.com/cyberdudeuk/ai-capability-governance/actions/workflows/checks.yml/badge.svg)](https://github.com/cyberdudeuk/ai-capability-governance/actions/workflows/checks.yml)
[![gds-dtx readiness: ready with exceptions, 10 of 10 GDS Way MUST checks met](docs/conformance/badge.svg)](docs/conformance/report.md)
[![WCAG 2.2 AA target](https://img.shields.io/badge/accessibility-WCAG%202.2%20AA%20target-00703c)](ACCESSIBILITY.md)
[![Content: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-blue)](https://creativecommons.org/licenses/by/4.0/)

Plain answers, short tools and a full playbook for using AI well in public services.

### [Open the site →](https://cyberdudeuk.github.io/ai-capability-governance/)

You do not need GitHub, an account or any technical knowledge. It works on a phone, and nothing you type leaves your browser.

## What do you want to do?

| I want to… | Go to |
| --- | --- |
| Get a quick answer | [Common questions](https://cyberdudeuk.github.io/ai-capability-governance/#questions) |
| Find out whether I can use AI for a task | [Five questions](https://cyberdudeuk.github.io/ai-capability-governance/#tool-route) |
| Know how much checking my work needs | [2-minute review triage](https://cyberdudeuk.github.io/ai-capability-governance/#tool-triage) |
| Record how I used AI | [Evidence pack](https://cyberdudeuk.github.io/ai-capability-governance/#tool-evidence) |
| Build or govern an AI agent | [Describe your agent](https://cyberdudeuk.github.io/ai-capability-governance/#ch-raiagents) |
| Buy AI or make the case for it | [Cost and value](https://cyberdudeuk.github.io/ai-capability-governance/#ch-value) |
| Look up a word | [Glossary](https://cyberdudeuk.github.io/ai-capability-governance/#glossary) |
| Say what is wrong, missing or hard to use | [Contact form](https://github.com/cyberdudeuk/ai-capability-governance/issues/new?template=contact.yml) (needs a free GitHub account) |

**Status:** prototype. It is not official GOV.UK guidance and does not replace your organisation's policies, data protection
officer, security team or legal advice.

| | |
|---|---|
| **Version** | 3.5.1, 24 December 2026 ([what changed](CHANGELOG.md)) |
| **Review** | Last reviewed 13 November 2026 ([record](docs/content-review-2026-11-13.md)). Next review due 13 February 2027 |

## Beginner

New to AI in public services? Read the four principles below, then the [beginner guide](docs/user-guide/beginner.md).

1. **Humans remain accountable.** AI never grants authority a person does not already hold.
2. **AI outputs are verified, not trusted by default.** Every claim traces to a citable source.
3. **Public value, equality and accessibility are built in**, screened before delivery, not audited after.
4. **Evidence, metadata and provenance are mandatory** for anything material or public-facing.

## Intermediate

Using, buying or approving AI, and need to show it is governed? Start with the
[H0 to H5 review model](https://cyberdudeuk.github.io/ai-capability-governance/#assurance), then the
[intermediate guide](docs/user-guide/intermediate.md).

## Advanced

Building, assuring or reusing this guidance, including in code? See the [advanced guide](docs/user-guide/advanced.md) and the
sections below. To help, read [CONTRIBUTING.md](CONTRIBUTING.md): every factual claim needs a dated, authoritative source.

<details>
<summary><strong>Repository map, build and automation</strong></summary>

### Repository map

| Path | What it is |
| --- | --- |
| `index.html`, `styles.css`, `playbook.css` | The site. All content is in the HTML and readable without JavaScript |
| `app.js`, `playbook.js`, `views.js` | The tools; the drawer, route tool and read marks; one view at a time and search |
| `data/questions.json` | The common questions, their answers and sources |
| `data/playbook.json` | The playbook: 85 chapters in 12 parts. Edit this, never the generated blocks in `index.html` |
| `data/ai-data-governance-signals.json` | The open signals register, shared with the internal BOT toolkit |
| `tools/check_site.py` | Static checks, each naming the defect it prevents ([defect register](docs/defect-register.md)) |
| `tools/check_browser.py` | Browser checks in Chrome at 1280, 390 and 320px, including search, one view at a time and accessibility |
| `tools/build_playbook.py` | Rebuilds the playbook, common questions, menus and drawer |
| `data/signals-public.json` | Which signals the public copy holds back, and why, and which cite the primary source |
| `tools/sync_signals.py` | Copies the master register here and applies those decisions |
| `tools/build_signals.py` | Rebuilds the Signals section from the register; never edit that section by hand |
| `tools/health.py` | Weekly health run: review date and signals freshness |
| `tools/digest.py`, `tools/triage.py`, `tools/trials.py` | Estate routines: they report and label, never change content |
| `tests/` | Vaccination tests (every check must fail on a deliberate break) and automation tests |
| `ops/automation.yaml` | Every workflow, its tier, when it runs and what it may change |
| `docs/` | [Decisions](docs/adr/0001-rename-and-scope.md), [defect register](docs/defect-register.md), [settings checklist](docs/repo-settings.md), [user guides](docs/user-guide/advanced.md) |
| `.github/` | Issue forms, labels as code, workflows, Dependabot and the pull request template |

### Build and check locally

```bash
pip install -r requirements.txt
python3 tools/check_site.py
python3 -m unittest discover -s tests -v
node --check app.js && node --check playbook.js && node --check views.js
python3 tools/check_browser.py         # needs Chrome; set CHROME to its path
python3 -m http.server 8000   # then open http://localhost:8000
```

### Routines, and how a person stays in control

A change reaches `main` only through a pull request that has passed the checks, and the publish workflow checks again before it deploys only the site files to GitHub Pages.
Every workflow is declared in [`ops/automation.yaml`](ops/automation.yaml) with a tier from 0 (observe) to 3 (person
only): checks on every pull request, a Monday health run and digest, weekday triage, labels as code, CodeQL, OpenSSF
Scorecard and dependency review. Nothing merges itself. The kill switch is the repository variable `AUTOMATION` set to
`off`. Near misses go in the [occurrence form](https://github.com/cyberdudeuk/ai-capability-governance/issues/new?template=occurrence.yml), without blame.
The weekly signals scan runs outside the repository. Its update arrives as a pull request once its scheduled task has the prompt in `ops/signals-scan-prompt.md` (D-52).

</details>

<details>
<summary><strong>Every way to report or suggest something</strong></summary>

| I want to… | Route |
| --- | --- |
| Ask a question or give feedback | [Contact form](https://github.com/cyberdudeuk/ai-capability-governance/issues/new?template=contact.yml) |
| Report a bug | [Bug report](https://github.com/cyberdudeuk/ai-capability-governance/issues/new?template=bug_report.yml) |
| Report an accessibility barrier | [Accessibility issue](https://github.com/cyberdudeuk/ai-capability-governance/issues/new?template=accessibility_issue.yml) |
| Suggest a feature or resource | [Feature request](https://github.com/cyberdudeuk/ai-capability-governance/issues/new?template=feature_request.yml) |
| Correct out-of-date content | [Content correction](https://github.com/cyberdudeuk/ai-capability-governance/issues/new?template=content_correction.yml) |
| Suggest a signal | [Signal suggestion](https://github.com/cyberdudeuk/ai-capability-governance/issues/new?template=signal_suggestion.yml) |
| Report a vulnerability | [Security policy](SECURITY.md): private reporting, never a public issue |

</details>

## Part of a wider set of projects

This is one of several public projects listed on the owner's launchpad at [cyberdudeuk.github.io](https://cyberdudeuk.github.io/),
alongside the [DAM capability playbooks](https://cyberdudeuk.github.io/dam-capability-playbooks/), the
[Data Quality Commons](https://cyberdudeuk.github.io/dq-commons/), [DCAT-AP-UK](https://cyberdudeuk.github.io/dcat-ap-uk/) and
the [GitHub Repos Asset Catalogue](https://cyberdudeuk.github.io/github-repos-asset-catalogue/).

## Governance and licence

| | |
| --- | --- |
| Owner | AI Capability Governance working group |
| Content licence | [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/) (CC BY 4.0). Crown copyright material quoted in it stays under the Open Government Licence v3.0. |
| Code licence | [MIT](LICENSE) |
| Accessibility | [Accessibility statement](ACCESSIBILITY.md) (designed to WCAG 2.2 AA; not independently audited) |
| Security | [SECURITY.md](SECURITY.md) |
| Support | [SUPPORT.md](SUPPORT.md) |
| Conduct | [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) |
| Citation | [CITATION.cff](CITATION.cff) |
