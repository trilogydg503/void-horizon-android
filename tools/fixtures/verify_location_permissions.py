r"""Verify location fixture reports from LocationPermissionsTest (runs named location*).

Automated runs never approve an Android dialog, so any granted report is a failure.
The page reports only event names, never coordinates.

Usage: python tools\fixtures\verify_location_permissions.py --since-file logs\<start>.txt
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--since-file", required=True)
    args = parser.parse_args()
    since = datetime.fromisoformat(Path(args.since_file).read_text(encoding="utf-8-sig").strip()).timestamp()
    log = ROOT / "logs/fixtures/capture-permissions.jsonl"
    records = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
    records = [row for row in records if row["time"] >= since and row["run"].startswith("location")]
    events = [row["event"] for row in records]
    if any(event in ("granted", "location-granted", "notification-granted") for event in events):
        raise SystemExit("FAIL: automated location fixture obtained a capability")
    denials = sum(event == "location-denied-1" for event in events)
    # bug036 (normal + private), real-page prompt test (normal + private, twice each), planted-record test.
    if denials < 7:
        raise SystemExit(f"FAIL: expected at least 7 location-denied-1 reports, found {denials}")
    if "notification-denied" not in events:
        raise SystemExit("FAIL: missing notification-denied")
    print(f"PASS: {len(records)} location page reports; {denials} location denials; no granted reports")


if __name__ == "__main__":
    main()
