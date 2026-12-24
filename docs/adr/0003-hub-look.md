# ADR 0003: Use the Data Asset Management Hub's look

Status: accepted, 24 December 2026. Decided by the owner, who chose option B below.

## Context

The owner asked for an assessment of a redesign inspired by the
[Data Asset Management Hub](https://gds-dtx.github.io/data-asset-management-hub/). Four options were put forward, and
option C was built first as a draft.

## Options

| Option | For | Against | Effort |
| --- | --- | --- | --- |
| A. Keep the earlier look | No risk | 12 competing accents, labels in capitals, no clear status notice | None |
| **B. Use the Hub's look (chosen)** | Familiar to people who use both. One clear action, a light menu row, a status notice | Can make a personal project look official. Must follow Hub changes | Medium, then small and ongoing |
| C. Hub structure with its own "signal box" identity | Distinct | One more look to learn and maintain. Untested | Small |
| D. Rebuild from scratch | Could split the very large page | Months of work before any evidence of what to build | Large |

## Decision

`theme.css` carries the Hub's colours, masthead, notice bar, menu row, banner, cards, icon tiles and section colours, in
light and dark. It loads last, so removing its one `<link>` takes the styling off.

What stays this portal's own: its name, its logo, its content and its high contrast mode. No government branding is used.

## Consequences

- **It could be mistaken for an official service.** The first line under the masthead of every page says it is not one.
  Check S34 fails if that line goes.
- **The Hub will change and this will not follow by itself.** Compare the two at each content review. The colours sit in
  one block at the top of `theme.css`.
- **System typefaces replace Figtree**, as on the Hub. Figtree stays as a fallback.
- **On phones** the masthead holds Search and Menu only. The display controls are in the menu.
- Nobody has been watched using it yet. `docs/artefacts/08-usability-test-pack.md` is ready for that.
