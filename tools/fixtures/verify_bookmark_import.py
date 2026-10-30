"""Import never navigates to fixture bookmarks; playback advances without a reload."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import urlsplit, parse_qs


def audit(rows):
    def run(row):
        return parse_qs(urlsplit(row.get('path', '')).query).get('run', [''])[0]
    results = []
    for key, path in [('bmimport-control', '/history/page.html'), ('bmimport-media', '/media-bg.html')]:
        docs = [r for r in rows if run(r) == key and r.get('sec_fetch_dest') == 'document']
        results.append((key, len(docs) == 1 and urlsplit(docs[0]['path']).path == path))
    forbidden = [r for r in rows if run(r).startswith('bmimport-never')]
    results.append(('no imported bookmark opened', not forbidden))
    media = [parse_qs(urlsplit(r['path']).query) for r in rows if run(r) == 'bmimport-media' and '/ok/media-report' in r['path']]
    ticks = {q.get('t', [''])[0] for q in media if q.get('ev') == ['tick'] and q.get('paused') == ['false']}
    results.append(('playback advancing until one Stop', len(ticks) >= 2 and sum(q.get('ev') == ['pause'] for q in media) == 1))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--since-file', type=Path, required=True)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding='utf-8-sig').strip()).timestamp()
    rows = [row for line in Path('logs/fixtures/requests.jsonl').read_text(encoding='utf-8').splitlines()
            if line.strip() and (row := json.loads(line)).get('t', 0) >= since]
    result = audit(rows)
    for name, ok in result:
        print(('PASS ' if ok else 'FAIL ') + name)
    raise SystemExit(0 if all(ok for _, ok in result) else 1)


if __name__ == '__main__':
    main()
