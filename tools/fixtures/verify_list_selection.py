"""Verify disabled lists allow their probes and are absent from download traffic."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def audit(requests, lists):
    failures = []
    runs = {'sel-all', 'sel-noads', 'sel-notrackers', 'sel-private', 'sel-restart'}
    for run in sorted(runs):
        hits = [r for r in requests if parse_qs(urlsplit(r.get('path', '')).query).get('run') == [run]]
        controls = [r for r in hits if parse_qs(urlsplit(r['path']).query).get('probe') == ['ok']]
        if len(controls) != 1:
            failures.append(f'{run}: expected one allowed control, got {len(controls)}')
            continue
        expected = parse_qs(urlsplit(controls[0]['path']).query)
        for key in ('el', 'ep', 'fb'):
            arrived = any(parse_qs(urlsplit(r['path']).query).get('probe') == [key] for r in hits)
            if arrived != (expected[key] == ['0']):
                failures.append(f'{run}: {key} arrived={arrived}, expected blocked={expected[key]}')
    # uBlock filters is in every set (owner request 2026-12-01), so every plan downloads it.
    plans = {'ok-209901010021': {'easyprivacy.txt', 'ublock-filters.txt'},
             'ok-209901010022': {'easylist.txt', 'ublock-filters.txt'},
             'ok-209901010023': {'easylist.txt', 'fanboy-annoyance.txt', 'ublock-filters.txt'}}
    for scenario, wanted in plans.items():
        hits = [r for r in lists if r.get('scenario') == scenario]
        if {r.get('file') for r in hits} != wanted or len(hits) != len(wanted):
            failures.append(f'{scenario}: downloaded {[r.get("file") for r in hits]}, expected {sorted(wanted)}')
        if any(r.get('cookie_present') or r.get('referer_present') or r.get('method') != 'GET' for r in hits):
            failures.append(f'{scenario}: unsafe download headers or method')
    media = [r for r in requests if parse_qs(urlsplit(r.get('path', '')).query).get('run') == ['sel-media']]
    if sum(urlsplit(r['path']).path == '/media-bg.html' for r in media) != 1:
        failures.append('sel-media: page loaded other than exactly once')
    events = [parse_qs(urlsplit(r['path']).query) for r in media if '/ok/media-report' in r['path']]
    ticks = [float(q['t'][0]) for q in events if q.get('ev') == ['tick'] and q.get('paused') == ['false']]
    if len(set(ticks)) < 2 or sum(q.get('ev') == ['pause'] for q in events) != 1:
        failures.append('sel-media: no advancing playback or unexpected pauses')
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--since-file', required=True, type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding='utf-8-sig').strip()).timestamp()
    def read(name):
        return [r for line in Path('logs/fixtures', name).read_text(encoding='utf-8').splitlines()
                if line.strip() and (r := json.loads(line)).get('t', 0) >= since]
    failures = audit(read('requests.jsonl'), read('list-requests.jsonl'))
    for failure in failures:
        print('FAIL', failure)
    print('PASS: 5 request scenarios and 3 exact download plans' if not failures else 'FAIL')
    raise SystemExit(bool(failures))


if __name__ == '__main__':
    main()
