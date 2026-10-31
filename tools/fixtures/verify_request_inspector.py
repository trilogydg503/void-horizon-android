"""Slice 8 audit: the request inspector never reloads a page and its Blocked rows never arrived.

Reads the fixture log (logs/fixtures/requests.jsonl) written since --since-file.
RequestInspectorTest loads cold.html under insp-* run markers. Opening the inspector must not
add a document load; only the explicit Reload page does. Blocked cold.html resources
(/ads/, /track/) never reach the server; allowed ones arrive once per document.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

# run -> cold.html document loads: one load, plus each explicit "Reload page" of that run's page.
DOCUMENTS = {'insp-cold': 2, 'insp-paused': 2, 'insp-closed': 1, 'insp-switch': 1, 'insp-private': 2}
ALLOWED = ('/ok/allowed.js', '/ok/photo.gif', '/ok/frame.html', '/ok/data.json')
BLOCKED_PREFIXES = ('/ads/', '/track/')


def audit(rows):
    runs = {}
    for r in rows:
        parts = urlsplit(r.get('path', ''))
        run = (parse_qs(parts.query).get('run') or [''])[0]
        if run.startswith('insp-'):
            runs.setdefault(run, []).append((parts.path, r.get('sec_fetch_dest', '')))
    results = []
    for run, documents in DOCUMENTS.items():
        seen = runs.get(run, [])
        loads = sum(1 for path, dest in seen if path == '/cold.html' and dest == 'document')
        results.append((f'{run}-documents', loads == documents, f'documents={loads} expected={documents}'))
        blocked = sorted(path for path, _ in seen if path.startswith(BLOCKED_PREFIXES))
        results.append((f'{run}-blocked-never-arrived', not blocked, ', '.join(blocked) or 'none'))
        for path in ALLOWED:
            count = sum(1 for p, _ in seen if p == path)
            results.append((f'{run}-{path}', count == documents, f'arrivals={count} expected={documents}'))
    unknown = sorted(set(runs) - set(DOCUMENTS))
    results.append(('no-other-insp-requests', not unknown, ', '.join(unknown) or 'none'))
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
