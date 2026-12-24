# Changelog

The site's own changelog, with fuller wording, is in its Transparency section.

## 3.6.0, 24 December 2026: the Hub's look

- The portal now looks like the Data Asset Management Hub: the same colours, masthead, menu row, banner, cards and icon tiles.
  It keeps its own name and logo (ADR 0003).
- A notice at the top of every page says this is not an official government service.
- One main action on the front page, and icons on the common tasks.
- On phones the masthead holds Search and Menu; dark mode, contrast and text size are in the menu.
- Fixed: table headings covered the first rows (D-59), and 228 playbook labels ran into the next word (D-60).

## 3.5.1, 24 December 2026: corrections and signals

### Fixed

- Four entries said the ICO's guidance on automated decision-making was a draft. The final version was published on 9 December 2026 (D-54).
- "Do we need a data protection assessment or a transparency record?" named central government departments only. Arm's length bodies that deal with the public must publish transparency records too (D-55).
- The page metadata gave the wrong licence: the content is CC BY 4.0, not the Open Government Licence (D-56).
- The Signals section had missed four weekly scans (D-52).

### Changed

- New signals appear only if a reader can check them: the link goes to the thing itself and more than its headline was read. Ten of the 33 waiting signals now cite the regulator or public body directly; 23 are held, with the reason recorded in `data/signals-public.json` (D-53).
- Signals read at their own source come first.
- No signal links to a person's profile any more. Of 17 older ones that did, 3 now cite the original and 14 are removed.

### Added

- `tools/sync_signals.py`, checks S31 and S32, and a health warning for "not confirmed as published" notes older than 90 days.

## 3.5.0, 24 December 2026: answers first

People at a community demo in November found the portal very useful but almost too comprehensive, and asked for help with
how to use it. This release changes how you find things. No guidance was removed.

- **One thing at a time.** The page shows one section or chapter, not all of them. On a phone the long page was 788 screens;
  the home view is now about 9. Chapters have previous and next links and a reading time. "Show everything on one page" in
  the footer brings the long page back, and without JavaScript the page still reads in full.
- **Search in your own words.** The old search hid sections that lacked the exact phrase, so "which AI tools are approved"
  found nothing. The new one ranks questions, tools, chapters and terms, and links straight to them.
- **Sixteen common questions** on the front page, each with a short answer, its official source and what to do next. They
  include what to base your rules on, sensitive information, note-takers, training, assistive technology, jobs and the
  environment. They live in `data/questions.json`.
- **Tasks first.** Common tasks come before routes by job and by level, which now open when you want them.
- **Calmer.** The guidance strip stays still unless you start it. On phones it is hidden and the contents drawer starts closed.
- **A shorter README** that starts with what you want to do.
- Fixed: the "How to use this guide" chapter said 87 chapters (there are 85); the contents drawer had marked Tools as New
  since 3.2.0.
- New checks S29, S30 and B12 to B16, each proven to fail on a deliberate break. See D-47 to D-51 in the
  [defect register](docs/defect-register.md).

## 3.4.0, 22 November 2026: human oversight, from the RAIDU work

- Nine new playbook chapters from the public parts of the Responsible AI and Data Use (RAIDU) work. In *Assure and
  govern*: human oversight principles, oversight controls, measuring oversight, human-side risks and priorities,
  verifying AI-assisted work. In *Operate and oversee*: an oversight runbook with governance templates. In *People and
  adoption*: neuroinclusive AI at work. In *Reference*: an oversight crosswalk and an obligations register of 164 entries
  across the four nations.
- 112 glossary terms added (62 to 174), only where the term was not already defined.
- Every item keeps its evidence grade; proposals are labelled as proposals. Unresolved items, and everything resting
  only on internal sources (meeting and community-call notes, working papers, project records, the vendor tool
  catalogue), are withheld. Every cited source was link-checked: 145 of 155 answer and the one that has gone is unlinked.
  See [the classification record](docs/content-classification-2026-11-22-raidu.md).
- Fixed, each with a check that fails without the fix (see the [defect register](docs/defect-register.md)):
  - D-40: conversation provenance in one merged row; check S22 now bans it.
  - D-41 and D-42: sideways scroll on phones from hidden link text in tables and from long field names in cards.
  - D-43: every part was flagged New; now only the chapters and parts added in this release are (check S28).
  - D-44: tables shrank to one word a line on phones; they now keep a readable width and scroll in their frame
    (check B11).
- The site check now counts its own checks instead of printing a typed number.
## Unreleased

### Fixed: found in the visual inspection of 20 November 2026

- **Page search works again.** It looked only at sections that were direct children of `main`, so after the 3.3.0
  drawer layout it searched the front page alone: "toolkit", "triage" and "roadmap" found nothing. It now searches
  every top-level section, wherever the layout nests it. Browser check B8 (D-36).
- **Escape closes the menu** and returns focus to the Menu button; before, only choosing a link closed it
  (WCAG 2.1.2). Browser check B9 (D-37).
- **Source counts agree.** Four hand-typed counts (description, start-here task, knowledge layer, resource library)
  said 68 sources; the library holds 69, as the front-page figure already said. Check S27 (D-38).
- **The masthead stays on one line on laptops.** At 1280px menu labels and the tagline wrapped; labels now never wrap,
  1180 to 1365px is a compact masthead, and below 1180px the menus fold behind the Menu button. Browser check B10 (D-39).

### Changed: content licence

- The portal's own content is now under Creative Commons Attribution 4.0 (CC BY 4.0), not the Open Government Licence: this is a personal project, not government work. Crown copyright material quoted in it stays under OGL v3.0. Code stays MIT. New check S26 (D-35).

## 3.3.0 — 18 November 2026

### Changed: one portal, after the original portal's design

- **One portal.** The playbook moved into `index.html`. One masthead with six grouped menus and a call to action,
  so it never overflows; one contents drawer for the whole portal (a labelled switch retracts it; parts with icons,
  counts, new flags and read marks); one glossary; one footer. `playbook.html` now redirects into the portal.
- **Redesigned after the original AI Capability Governance portal**, its visuals used as the blueprint: the Figtree
  typeface (self-hosted, SIL Open Font Licence, `fonts/`), the navy front page with the orbit illustration and glass
  panels, the "guidance in force" ticker (pauses on hover, focus or its button; still when reduced motion is set),
  white "what do you want to do?" cards with coloured top borders, tinted part cards for the contents, and the
  chapter view with part chips, chapter numbers and progress bars. Dark and high-contrast themes kept.
- **One glossary**: 39 playbook terms merged into the portal glossary (now 62); existing definitions kept (D-34).
- Order of precedence: start, playbook, tools, assurance and delivery, knowledge, then about.
- Check S25 (D-32); ticker overflow fixed (D-33).

## 3.2.0 — 18 November 2026

Includes the repository-standards work listed below under "Since 3.1.0".

### Added

- **Agent governance playbook** (`playbook.html`): the public edition of an internal AI agent governance toolkit.
  77 chapters in 12 parts, rebuilt as plain semantic content that reads without JavaScript; a retractable contents
  drawer with icons, counts and new flags; a chapter filter; tabs for reading, the route tool, the knowledge map and the
  method; a working “Can I use AI for this?” route tool; a knowledge map; a QR and barcode colophon.
- Open exchange: the full content as `data/playbook.json` and the part and chapter taxonomy as SKOS in JSON-LD
  (`data/playbook-taxonomy.jsonld`).
- `docs/content-classification-2026-11-18.md`: every chapter's decision. Ten chapters are withheld, each with a reason.
- Checks S21 to S24 and browser checks B5 to B7 (axe-core, WCAG 2.2 AA, light and dark), each with a negative test.

### Fixed

- Masthead line that repeated the old name (D-28); dark-mode contrast on buttons, chips and badges (D-30); keyboard
  access to the YAML example (D-31).


### Since 3.1.0: repository standards for the move to gds-dtx, 17 November 2026

- The Cabinet Office vulnerability disclosure route in `SECURITY.md`.
- Pre-commit hooks: detect-secrets against a new `.secrets.baseline`, YAML and JSON checks, whitespace fixes, and gitlint for GDS Way commit messages (`.gitlint`).
- `.secrets.baseline` with every candidate audited, and the audit recorded in `docs/compliance/secrets-audit.md`.

### Changed

- Replaced the old directorate name with Government Data Directorate in `ops/signals-scan-prompt.md`.

- Checks now run Ruff (Python) and ESLint (JavaScript) and fail on any finding (D-24). Eleven findings fixed, including
  browser-check listeners that could record an error against the wrong page. Part of applying the secure development
  standard to every project.

## 3.1.0 — 13 November 2026

Content review, due since 8 November 2026 (`docs/content-review-2026-11-13.md`).

- **Withdrawn source removed.** The Generative AI Framework for HMG was withdrawn on 10 February 2025 and replaced by the AI Playbook for the UK Government. It is no longer listed, and toolkit asset TK-08 now anchors to the AI Playbook.
- **Automated decision-making law updated.** Added the Data (Use and Access) Act 2025, which replaced UK GDPR Article 22 with Articles 22A to 22D from 5 February 2026, and the ICO's draft guidance on automated decision-making. Added "meaningful human involvement" to the glossary, because it decides whether a decision counts as solely automated.
- **ICO guidance flagged as under review.** The ICO says its guidance on AI and data protection, its AI risk toolkit and its DPIA guidance are under review after the 2025 Act.
- **Links.** The ICO AI risk toolkit (now 404 at its old address), ISO/IEC 42001, the Turing's AI ethics guide and the W3C Web Sustainability Guidelines have moved; all four are updated. The 8 sites that refuse automated checks were opened by hand in a browser and all load.
- **Greening Government ICT strategy** marked as covering 2020 to 2025, with its successor on the way.
- **Agent answers (issue 16).** The evidence pack has a new optional field for the data definitions an agent's answer relied on, with each one's review level. Anything below H2 is flagged as not certified. Browser check B4 tests it. The advanced guide adds a worked example on reviewing an answer an agent built from those definitions, with its transparency and automated decision-making duties.
- **Signals.** Brought the register up to the master copy in the BOT app (version 1.1.0: S22 to S27 from the 9 November scan had not reached this site, D-23). Added S28, NVIDIA Auto Ontology, read from its repository rather than search results, and labelled as such (D-22). Register now version 1.2.0. The owner's LinkedIn post (S00) is partly read: its opening line, author handle and date. The rest is behind LinkedIn's security check, so it stays pending.
- **New checks.** The weekly link check now reads each page for a withdrawal notice (D-20) and retries a timeout before calling a link broken (D-21). S20 keeps the no-JavaScript copy in step with the data, and S5 now covers CITATION.cff and the README (D-19). S19, merged in #20, stops published docs pointing at a pull request "until it merges" (D-18).

## 3.0.1 — 8 November 2026

- Replaced the broken NCSC post-quantum guidance link and four moved links, after an automated check of all 68 resource links (`docs/link-review-2026-11-08.md`). 11 sites refuse automated checks and are still to be checked by hand; the content review is still due.
- The Monday health run now checks every resource link and opens a health issue for any that break or move.
- Fixed the duplicate pins and steps left by Dependabot updates, with checks so they cannot return.
- Stopped committing compiled Python cache files. They had been in the repository since 3.0.0 and made merges conflict; a `.gitignore` and check S18 keep them out.

## 3.0.0 — 8 November 2026

- Renamed from the Public AI Utility Toolkit to **AI Capability Governance and Implementation**, the public edition of the BOT AI governance toolkit, and moved from the account's root address to its own repository and address. The root address becomes the owner's project launchpad.
- Added **Signals**: a weekly horizon scan of AI and data governance content, with attribution, evidence labels and an open JSON register.
- Added **Beginner, Intermediate and Advanced** levels to every persona, journey and common task, a "How much do you already know?" table, and a new data or AI governance lead persona.
- **Contact is by form only**: removed the email-client route, the mailbox setting and the reply-address field; replaced the two addresses in the worked metadata example with a role and the form.
- Added the issue forms the contact links already pointed to (they were missing), plus contact, signal and near-miss forms.
- Added the estate contract: automation policy, checks on every pull request, weekly health run and digest, triage, labels as code, CodeQL, Scorecard, dependency review, releases and Dependabot.
- Added this changelog, an accessibility statement, security, support, contributing and citation files, and beginner, intermediate and advanced guides.
- Fixed the page scrolling sideways on small phones (320px wide), present since 2.0.0, and added browser checks at three widths.
- Publishing now runs every check first and publishes only the site files; every action is pinned to a full commit.
- Not done: the 68 resource links were not re-verified, so the review dates are unchanged and the review is shown as due.

## 2.0.0 — 8 August 2026

Task-first entry points, six interactive tools, a tiered resource library, the H0–H5 review table, RACI, transparency and redress commitments, MoSCoW roadmap, glossary and FAQ, display modes, site search and a print stylesheet.

## 1.0.0

Concept portal: mission, knowledge corpus, toolkit, assurance workflow, catalogue, UCD and code of practice.
