"""Audit the isolated BUG-013 startup fault, using server arrivals instead of UI counters."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--stage", required=True, choices=("waiting", "continued"))
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in Path("logs/fixtures/requests.jsonl").read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    hits = [urlsplit(row["path"]).path for row in rows if row["t"] >= since and parse_qs(urlsplit(row["path"]).query).get("run") == ["startupfault"]]
    expected = {"/ads/panel.js", "/ads/panel.gif", "/track/panel", "/ok/photo.gif"}
    ok = not hits if args.stage == "waiting" else expected.issubset(hits)
    print(f"{'PASS' if ok else 'FAIL'} startup {args.stage}: fixture arrivals={len(hits)}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
