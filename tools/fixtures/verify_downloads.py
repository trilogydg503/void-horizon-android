"""Audit DownloadsTest from the fixture server's own log.

- dlreport, dlapk, dldecline, dlslow, dlevil: the download was requested exactly once
  (Gecko's own request; the app never re-fetches).
- dlblocked: the blocked download URL never reached the server.

Usage (repo root):
    python tools\\fixtures\\verify_downloads.py --since-file logs\\downloads-start.txt
"""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ONCE = ["dlreport", "dlapk", "dldecline", "dlslow", "dlevil", "dlkeep", "dlfresh"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--log", default="logs/fixtures/requests.jsonl", type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in args.log.read_text(encoding="utf-8-sig").splitlines() if line.strip()]

    def hits(run):
        return [r for r in rows if r["t"] >= since and parse_qs(urlsplit(r["path"]).query).get("run") == [run]]

    failed = False
    for run in ONCE:
        n = len([r for r in hits(run) if urlsplit(r["path"]).path.startswith("/download/")])
        ok = n == 1
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} {run}: download requests={n} (want 1)")
    blocked = hits("dlblocked")
    ok = not blocked
    failed |= not ok
    print(f"{'PASS' if ok else 'FAIL'} dlblocked: arrivals={len(blocked)} (want 0)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
