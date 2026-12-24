# ADR 0003: Give the portal its own identity

Status: proposed, 24 December 2026. The owner decides by merging or closing the pull request.

## Context

The owner asked for an assessment of a redesign inspired by the
[Data Asset Management Hub](https://gds-dtx.github.io/data-asset-management-hub/), with an identity of its own.

Looked at side by side, the two are already close: a dark navy masthead, a dotted hero with rings, rounded cards and one
colour per section. What the Hub does better is structure: a light navigation row, one clear action, fewer competing
accents and an honest status notice. What this portal lacks is a look that says what it is about.

Research so far is one group's feedback: useful, but almost too comprehensive. Nobody has been watched using it.

## Options

| Option | For | Against | Effort |
| --- | --- | --- | --- |
| A. Keep the current look | No risk. Test with users first | Stays easy to confuse with the Hub. 12 accent colours and labels in capitals add noise | None |
| B. Wear the Hub's skin | Familiar to people who use both | Makes a personal project look like an official one. Two sites that look alike but give different kinds of advice. Must follow every Hub change | Medium, then ongoing |
| C. Take the Hub's structure, with an identity of its own | Clear family resemblance in how it works, not how it looks. One extra stylesheet, removable in one line | Design is still a guess until it is tested | Small |
| D. Rebuild from scratch | Could split the very large page | Months of work for one maintainer, before any evidence of what to build | Large |

## Decision proposed: option C

**The idea is a signal box track diagram.** The portal already talks about finding your route, and its main message is that
a person stays in control. So every route in the diagram passes a yellow square, and the yellow square always means "a
person decides here". Yellow has no other job, except keyboard focus.

- Front page: the four real outcomes of "Can I use AI for this?", drawn as routes
- Contents: each part is a line and each chapter a stop, which fills in when it has been read
- 4 line colours in place of 12 accents: decide and fund, build, run, reference
- Flat, ruled panels; sentence case labels; sign lettering (Barlow Semi Condensed) for headings; Figtree for reading
- "A personal public-good project. Not official guidance." on the front page, which the old one did not say

Borrowed from the Hub: the light navigation, a single main action, the status notice and colour by section. Not borrowed: its
palette, masthead art, logo or card style. No government branding is used, and the diagram is not based on any
transport operator's map.

## Consequences

- `theme.css` loads last. Removing its `<link>` returns the old colours and type; the front page diagram and logo are
  in `index.html`.
- Two self-hosted font files (about 46 KB) under the SIL Open Font Licence.
- `styles.css` still holds the old look underneath. If this is kept after testing, fold the two together.
- Check S33 stops a stylesheet being linked but not published.

## What would change our minds

If round 1 of the [usability test](../artefacts/08-usability-test-pack.md) finds that people cannot say what the site is, or
read the diagram as decoration, change it. Test this version against the old one before folding them together.
