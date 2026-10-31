"""Slice 9 audit: what the third-party fixture server received for each cookie phase.

Reads the fixture log (logs/fixtures/requests.jsonl) written since --since-file.
ThirdPartyCookiesTest loads each run marker once; the frame server records whether this
run's synthetic cookie arrived (`tp_cookie`). Embedded = localhost page with a 127.0.0.1
frame; direct = 127.0.0.1 opened as the top-level page.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

FRAME = '/ok/cookie3p.html'
# run marker -> (Sec-Fetch-Dest, cookie the server must have received)
EXPECTED = {
    # Switch off (default): Gecko isolation. The embedded cookie comes back only under the same top site.
    'c3-iso-set': ('iframe', 'empty'),
    'c3-iso-again': ('iframe', '1'),
    'c3-iso-direct': ('document', 'empty'),
    'c3-iso-clear': ('iframe', '1'),
    'c3-iso-gone': ('iframe', 'empty'),
    # Switch on: no third-party cookie is stored or sent; first-party cookies still work.
    'c3-blk-set': ('iframe', 'empty'),
    'c3-blk-again': ('iframe', 'empty'),
    'c3-blk-fp-set': ('document', 'empty'),
    'c3-blk-fp-again': ('document', '1'),
    'c3-blk-embed': ('iframe', 'empty'),
    'c3-blk-fp-clear': ('document', '1'),
    # Private tabs follow the same switch.
    'c3-pblk-set': ('iframe', 'empty'),
    'c3-pblk-again': ('iframe', 'empty'),
    'c3-piso-set': ('iframe', 'empty'),
    'c3-piso-again': ('iframe', '1'),
}


def audit(rows):
    runs = {}
    for r in rows:
        parts = urlsplit(r.get('path', ''))
        run = (parse_qs(parts.query).get('run') or [''])[0]
        if run.startswith('c3-') and parts.path == FRAME:
            runs.setdefault(run, []).append((r.get('sec_fetch_dest', ''), r.get('tp_cookie', 'missing')))
    results = []
    for run, (dest, cookie) in EXPECTED.items():
        seen = runs.get(run, [])
        ok = seen == [(dest, cookie)]
        results.append((run, ok, f'seen={seen} expected={[(dest, cookie)]}'))
    unknown = sorted(set(runs) - set(EXPECTED))
    results.append(('no-other-c3-requests', not unknown, ', '.join(unknown) or 'none'))
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--since-file', required=True, type=Path)
    p.add_argument('--log', default='logs/fixtures/requests.jsonl', type=Path)
    args = p.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding='utf-8-sig').strip()).timestamp()
    rows = [r for s in args.log.read_text(encoding='utf-8').splitlines() if s.strip()
            and (r := json.loads(s)).get('t', 0) >= since]
    results = audit(rows)
    for name, passed, detail in results:
        print(f'{"PASS" if passed else "FAIL"} {name}: {detail}')
    raise SystemExit(0 if all(ok for _, ok, _ in results) else 1)


if __name__ == '__main__':
    main()
