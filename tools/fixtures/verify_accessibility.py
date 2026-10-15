"""Prove responsive/rotation scenarios keep one protected document rather than reloading it."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", required=True, type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in Path("logs/fixtures/requests.jsonl").read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    failed = False
    for run in ("a11yresize", "a11yrotate"):
        hits = [r for r in rows if r["t"] >= since and parse_qs(urlsplit(r["path"]).query).get("run") == [run]]
        paths = [urlsplit(r["path"]).path for r in hits]
        allowed = all(p in paths for p in ("/ok/allowed.js", "/ok/photo.gif", "/ok/data.json", "/ok/frame.html"))
        leaks = [p for p in paths if p.startswith(("/ads/", "/track/"))]
        ok = paths.count("/cold.html") == 1 and allowed and not leaks
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} {run}: documents={paths.count('/cold.html')}, controls={allowed}, leaks={len(leaks)}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
