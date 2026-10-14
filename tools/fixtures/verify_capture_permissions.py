"""Verify synthetic permission denials reported by the actual fixture pages."""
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
    records = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    records = [row for row in records if row["time"] >= since and row["run"].startswith("capture")]
    events = [row["event"] for row in records]
    if any(event in ("granted", "location-granted", "notification-granted") for event in events):
        raise SystemExit("FAIL: automated denial fixture obtained a capability")
    if sum(event.startswith("denied-") for event in events) < 2:
        raise SystemExit("FAIL: missing normal/private capture denial reports")
    for required in ("location-denied-1", "notification-denied"):
        if required not in events:
            raise SystemExit(f"FAIL: missing {required}")
    print(f"PASS: {len(records)} page reports; capture, location and notifications denied; no granted reports")


if __name__ == "__main__":
    main()
