"""Slice 5 audit: typing in the address bar sends nothing; only a tapped suggestion loads.

Reads the first-party fixture log (logs/fixtures/requests.jsonl) written since --since-file.
AddressSuggestionPhoneTest seeds pages, then types addresses whose run markers must never
reach the server, and taps one suggestion, which loads the seed page a second time.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

LOADED = {'sg-seed': 2, 'sg-away': 1, 'sg-seed2': 1}
TYPED_ONLY = ('sg-typed', 'sg-private', 'sg-off', 'sg-seed2x')


def audit(rows):
    runs = {}
    for r in rows:
        parts = urlsplit(r.get('path', ''))
        run = (parse_qs(parts.query).get('run') or [''])[0]
        if run.startswith('sg-'):
            runs.setdefault(run, []).append((parts.path, r.get('sec_fetch_dest', '')))
    results = []
    for run, expected in LOADED.items():
        seen = runs.get(run, [])
        ok = len(seen) == expected and all(p == '/history/page.html' and d == 'document' for p, d in seen)
        results.append((run, ok, f'documents={len(seen)} expected={expected}'))
    for run in TYPED_ONLY:
        seen = runs.get(run, [])
        results.append((run, not seen, f'requests={len(seen)} expected=0'))
    unknown = sorted(set(runs) - set(LOADED) - set(TYPED_ONLY))
    results.append(('no-other-sg-requests', not unknown, ', '.join(unknown) or 'none'))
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
