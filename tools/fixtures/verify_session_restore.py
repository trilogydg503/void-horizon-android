"""Audit restore against server arrivals, including first-navigation Shield and lazy loads."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--stage", choices=["regular", "death"], default="regular")
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in Path("logs/fixtures/requests.jsonl").read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    rows = [row for row in rows if row["t"] >= since]
    runs = ["restorelazy1", "restorelazy0"] if args.stage == "regular" else ["restoredeath1", "restoredeath0", "restoredeath2"]
    failed = False
    first_times = []
    for index, run in enumerate(runs):
        hits = [row for row in rows if parse_qs(urlsplit(row["path"]).query).get("run") == [run]]
        paths = [urlsplit(row["path"]).path for row in hits]
        leaks = sum(path.startswith(("/ads/", "/track/")) for path in paths)
        documents = [row for row in hits if urlsplit(row["path"]).path == "/cold.html"]
        allowed = sum(path.startswith("/ok/") for path in paths)
        expected = 0 if index == 2 else 1
        ok = not leaks and len(documents) == expected and (allowed > 0 if expected else not hits)
        failed |= not ok
        if documents:
            first_times.append(documents[0]["t"])
        print(f"{'PASS' if ok else 'FAIL'} {run}: documents={len(documents)} allowed={allowed} leaks={leaks}")
    lazy = len(first_times) == 2 and first_times[1] - first_times[0] >= 1
    failed |= not lazy
    print(f"{'PASS' if lazy else 'FAIL'} background page waited until selection")
    if args.stage == "regular":
        reports = [parse_qs(urlsplit(row["path"]).query) for row in rows if urlsplit(row["path"]).path == "/ok/restore-report"]
        reports = [row for row in reports if row.get("run") == ["restoreAutoplay"]]
        ok = len(reports) >= 2 and all(row.get("paused") == ["true"] and row.get("mutedPaused") == ["true"] for row in reports)
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} autoplay: {len(reports)} reports, audible/muted paused")
        offers = [row for row in rows if parse_qs(urlsplit(row["path"]).query).get("run") == ["restoreDownload"]]
        ok = len(offers) == 1
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} fresh download: requests={len(offers)}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
