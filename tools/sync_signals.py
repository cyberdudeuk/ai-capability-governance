#!/usr/bin/env python3
"""Copy the master signals register to the public site, applying the public screen (D-52, D-53).

The master is a working list drawn from search results. The public copy holds a new signal only if a reader can check
it: the link goes to the thing itself, and more than its headline was read. data/signals-public.json records, by signal
id, what is held back and why, and which signals now cite the primary source instead of somebody's profile.

Run: python3 -I tools/sync_signals.py <master.json>
A new id with no decision is held as "not yet reviewed", so nothing unreviewed is published. Exit 3 then says so.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = {'id', 'title', 'who', 'org', 'date', 'themes', 'region', 'url', 'summary', 'relevance', 'caution',
          'commercialInterest', 'evidence', 'sourceLabel'}
PROFILE = re.compile(r'linkedin\.com/in/', re.I)
BOT = re.compile(r'\bBOT(\'s|’s)?\b')  # the internal toolkit's name means nothing to a reader here
EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')


def public(master, screen):
    """Return (register for the site, ids nobody has decided on yet)."""
    held, primary, legacy = screen['held'], screen['primary'], set(screen['publishedBeforeScreen'])
    items, undecided = [], []
    for i in master['items']:
        n = i['id']
        if n in held:
            continue
        if n in primary:
            i = {**i, **primary[n]}
        elif n not in legacy and n not in screen['published']:
            undecided.append(n)
            continue
        extra = set(i) - FIELDS
        if extra:
            raise ValueError(f'{n} has fields the site does not know: {sorted(extra)}')
        if not i['url'].startswith('https://') or EMAIL.search(json.dumps(i, ensure_ascii=False)):
            raise ValueError(f'{n} has a link that is not https, or an email address')
        if PROFILE.search(i['url']) and n not in legacy:
            raise ValueError(f'{n} links to a personal profile')
        items.append({k: BOT.sub(r'this toolkit\1', v) if isinstance(v, str) else v for k, v in i.items()})
    return {**master, 'register': 'AI and data governance signals', 'items': items}, undecided


def main(argv=None):
    path = Path((argv or sys.argv[1:])[0])
    master = json.loads(path.read_text(encoding='utf-8'))
    screen = json.loads((ROOT / 'data' / 'signals-public.json').read_text(encoding='utf-8'))
    out, undecided = public(master, screen)
    target = ROOT / 'data' / 'ai-data-governance-signals.json'
    target.write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f"{len(master['items'])} in the master, {len(out['items'])} on the site, {len(screen['held'])} held, "
          f"{len(undecided)} waiting for a decision{': ' + ', '.join(undecided) if undecided else ''}")
    return 3 if undecided else 0


if __name__ == '__main__':
    sys.exit(main())
