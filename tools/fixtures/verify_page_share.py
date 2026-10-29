"""Audit Slice 3: copy/share never reloads the fixture document; audio keeps advancing."""
import argparse
from datetime import datetime
import json
from pathlib import Path


def audit(rows):
    results = []
    for run, path in [('share-copy', '/link.html'), ('share-private', '/link.html'), ('share-media', '/media.html')]:
        hits = [r for r in rows if r.get('run') == run]
        documents = [r for r in hits if r.get('dest') == 'document']
        results.append((run, len(documents) == 1 and documents[0]['path'] == path,
                        f'documents={len(documents)}'))
    media = [r.get('value', '') for r in rows if r.get('run') == 'share-media' and r.get('case') == 'media']
    positions = [float(s.split('t=')[1].split()[0]) for s in media if 't=' in s]
    results.append(('share-media playback', bool(positions) and max(positions) >= 4 and
                    all('paused=false' in s for s in media), f'reports={len(media)}'))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--since-file', required=True, type=Path)
    parser.add_argument('--log', type=Path, default=Path('logs/fixtures/context.jsonl'))
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding='utf-8-sig').strip()).timestamp()
    rows = [json.loads(s) for s in args.log.read_text(encoding='utf-8').splitlines() if s.strip()]
    results = audit([r for r in rows if r.get('t', 0) >= since])
    for name, ok, detail in results:
        print(f'{"PASS" if ok else "FAIL"} {name}: {detail}')
    raise SystemExit(0 if all(ok for _, ok, _ in results) else 1)


if __name__ == '__main__':
    main()
