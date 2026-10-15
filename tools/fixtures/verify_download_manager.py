"""Audit that download-manager scenarios use Gecko's one original request, with no re-fetch."""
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
    for run in ("managerremove", "managerdelete", "managermissing", "managerprivate", "managerapk",
                "managercancel", "managerpreserve", "manageridentity"):
        matches = [r for r in rows if r["t"] >= since and
                   parse_qs(urlsplit(r["path"]).query).get("run") == [run]]
        ok = len(matches) == 1 and urlsplit(matches[0]["path"]).path.startswith("/download/")
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} {run}: arrivals={len(matches)} (want 1)")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
