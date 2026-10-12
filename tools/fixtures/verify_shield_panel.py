"""Audit server-observed Shield panel tests; no phone state or browsing URLs printed."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--log", default="logs/fixtures/requests.jsonl", type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in args.log.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    failed = False
    for run in ("panelon2", "paneloff", "panelother", "panelbackon", "panelprivate", "panelspa"):
        hits = [r for r in rows if r["t"] >= since and parse_qs(urlsplit(r["path"]).query).get("run") == [run]]
        paths = [urlsplit(r["path"]).path for r in hits]
        targets = [p for p in paths if p.startswith(("/ads/", "/track/"))]
        allowed = paths.count("/ok/photo.gif")
        expected = {"/ads/panel.js", "/ads/panel.gif", "/track/panel"}
        ok = allowed > 0 and (expected.issubset(targets) if run == "paneloff" else not targets)
        print(f"{'PASS' if ok else 'FAIL'} {run}: ad/track arrivals={len(targets)}, allowed control={allowed}")
        failed |= not ok
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
