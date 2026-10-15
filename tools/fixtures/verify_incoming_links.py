r"""Audit IncomingLinksTest (and the manual cold-start check) from the fixture server's own log.

Opened runs: no /ads/ or /track/ request arrived (Shield attached before the tab's first
navigation), an /ok/ request arrived, and the page document was requested exactly once.
Never-opened runs (shared text left untouched, tab limit): not a single request arrived.

Usage (repo root):
    python tools\fixtures\verify_incoming_links.py --since-file logs\incoming-start.txt
    python tools\fixtures\verify_incoming_links.py --since-file logs\incoming-cold-start.txt --opened incomingcold --never
"""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

OPENED = ["incomingview", "incomingsharedopen"]
NEVER = ["incomingsharedwait", "incominglimit"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--log", default="logs/fixtures/requests.jsonl", type=Path)
    parser.add_argument("--opened", nargs="*", default=OPENED)
    parser.add_argument("--never", nargs="*", default=NEVER)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in args.log.read_text(encoding="utf-8-sig").splitlines() if line.strip()]

    def hits(run):
        return [urlsplit(r["path"]).path for r in rows
                if r["t"] >= since and parse_qs(urlsplit(r["path"]).query).get("run") == [run]]

    failed = False
    for run in args.opened:
        paths = hits(run)
        leaks = [p for p in paths if p.startswith(("/ads/", "/track/"))]
        allowed = sum(1 for p in paths if p.startswith("/ok/"))
        documents = paths.count("/cold.html")
        ok = not leaks and allowed > 0 and documents == 1
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} {run}: leaks={len(leaks)} allowed={allowed} documents={documents}")
    for run in args.never:
        count = len(hits(run))
        failed |= count != 0
        print(f"{'PASS' if count == 0 else 'FAIL'} {run}: requests={count} (want 0, never opened)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
