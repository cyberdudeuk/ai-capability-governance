#!/usr/bin/env python3
"""Health run (tier 0): review date and signals freshness. Prints findings; exit 0 healthy, 2 needs a person.

Run: python3 tools/health.py [--today YYYY-MM-DD]
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIGNALS_MAX_AGE_DAYS = 8  # D-46: the scan is weekly, so one missed run here means this copy has stopped receiving it
REVIEW_WARN_DAYS = 14
UNCONFIRMED_MAX_AGE_DAYS = 90  # D-54: 'not confirmed as published' went stale and nothing asked anyone to look again
MONTHS = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')


def problems(html, signals, today):
    out = []
    m = re.search(r'<meta name="next-review" content="(\d{4}-\d{2}-\d{2})">', html)
    if not m:
        out.append('No next-review date in index.html')
    else:
        due = dt.date.fromisoformat(m.group(1))
        if due <= today:
            out.append(f'Content review was due on {due}; re-verify sources, then update last-reviewed and next-review')
        elif (due - today).days <= REVIEW_WARN_DAYS:
            out.append(f'Content review due on {due} (within {REVIEW_WARN_DAYS} days)')
    stale = 0
    for y, mo, day, day2, mon, y2 in re.findall(
            r'not (?:been )?confirmed[^<]{0,60}?(?:(\d{4})-(\d\d)-(\d\d)|(\d{1,2}) (' + '|'.join(MONTHS) + r')[a-z]* (\d{4}))', html):
        when = dt.date(int(y), int(mo), int(day)) if y else dt.date(int(y2), MONTHS.index(mon) + 1, int(day2))
        stale += (today - when).days > UNCONFIRMED_MAX_AGE_DAYS
    if stale:
        out.append(f'{stale} "not confirmed" note(s) are more than {UNCONFIRMED_MAX_AGE_DAYS} days old; check whether the document is out')
    scanned = dt.date.fromisoformat(signals['scanned'])
    if (today - scanned).days > SIGNALS_MAX_AGE_DAYS:
        out.append(f'Signals register last scanned {scanned}, more than {SIGNALS_MAX_AGE_DAYS} days ago')
    if signals.get('pending'):
        out.append(f"{len(signals['pending'])} signal(s) pending content from the owner")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--today')
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    sig = json.loads((ROOT / 'data' / 'ai-data-governance-signals.json').read_text(encoding='utf-8'))
    p = problems(html, sig, today)
    print('Healthy' if not p else 'Needs attention:\n' + '\n'.join(f'- {x}' for x in p))
    return 2 if p else 0


if __name__ == '__main__':
    sys.exit(main())
