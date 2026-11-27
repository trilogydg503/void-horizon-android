"""Inline-completion audit: typing and completing in the address bar send nothing; only Go loads.

Reads the first-party fixture log (logs/fixtures/requests.jsonl) written since --since-file.
InlineAutocompletePhoneTest seeds pages, types prefixes that the app completes, and presses Go
on a completion (ia-seed's second load) and on a typed address after Backspace (ia-g). The
typed-only prefix and the pasted address must never reach the server.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

LOADED = {'ia-seed': 2, 'ia-away': 1, 'ia-gboard': 1, 'ia-g': 1, 'ia-seed3': 1}
TYPED_ONLY = ('ia-s', 'ia-gb')


def audit(rows):
    runs = {}
    for r in rows:
        parts = urlsplit(r.get('path', ''))
        run = (parse_qs(parts.query).get('run') or [''])[0]
        if run.startswith('ia-'):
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
    results.append(('no-other-ia-requests', not unknown, ', '.join(unknown) or 'none'))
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
