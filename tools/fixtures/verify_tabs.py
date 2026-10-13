"""Audit TabsTest from the fixture server's own log (no phone state, no browsing URLs).

For each run: no /ads/ or /track/ request arrived (Shield attached before the
tab's first navigation, including page-opened tabs), an /ok/ request arrived,
and the cold page document was requested exactly once (switching back to a tab
does not reload it).

Usage (repo root):
    python tools\\fixtures\\verify_tabs.py --since-file logs\\tabs-start.txt
"""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

RUNS = ["tabfirst", "tabsecond", "tabpopw"] + [f"tabchurn{i}" for i in range(20)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--log", default="logs/fixtures/requests.jsonl", type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in args.log.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    failed = False
    for run in RUNS:
        hits = [r for r in rows if r["t"] >= since and parse_qs(urlsplit(r["path"]).query).get("run") == [run]]
        paths = [urlsplit(r["path"]).path for r in hits]
        leaks = [p for p in paths if p.startswith(("/ads/", "/track/"))]
        allowed = sum(1 for p in paths if p.startswith("/ok/"))
        documents = paths.count("/cold.html")
        ok = not leaks and allowed > 0 and documents == 1
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} {run}: leaks={len(leaks)} allowed={allowed} documents={documents}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
