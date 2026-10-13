"""Audit the YouTube media fallback's real page events in the loopback server log."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", required=True)
    args = parser.parse_args()
    stamp = (ROOT / args.since_file).read_text(encoding="utf-8-sig").strip()
    since = datetime.fromisoformat(stamp).timestamp()
    reports = {}
    for line in (ROOT / "logs/fixtures/requests.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        parts = urlsplit(row["path"])
        if row["t"] < since or parts.path != "/ok/ytc-report":
            continue
        query = parse_qs(parts.query)
        run = query.get("run", [""])[0]
        if not run.startswith("ytc"):
            continue
        reports.setdefault(run, []).append(query)
    if len(reports) < 2:
        raise SystemExit("FAIL: expected at least two YouTube fixture runs")
    seeking = [rows for rows in reports.values() if sum(row.get("ev") == ["seeked"] for row in rows) >= 4]
    if not seeking:
        raise SystemExit("FAIL: seek commands did not reach the page")
    rows = seeking[-1]
    times = [int(row["t"][0]) for row in rows if row.get("ev") == ["seeked"]]
    expected = (20, 30, 20, 35)
    if not all(abs(actual - target) <= 2 for actual, target in zip(times[:4], expected)):
        raise SystemExit(f"FAIL: unexpected seek positions {times[:4]}")
    paused_seek = any(row.get("ev") == ["seeked"] and row.get("paused") == ["true"] for row in rows)
    if not paused_seek:
        raise SystemExit("FAIL: no server-observed paused seek")
    if not all(any(row.get("ev") == ["playing"] for row in events) for events in reports.values()):
        raise SystemExit("FAIL: a fixture run never played")
    print(f"device PASS (agent-observed): {len(reports)} video runs; 10 s forward/back, seek bar and paused seek reached the page")


if __name__ == "__main__":
    main()
