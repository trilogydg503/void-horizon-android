"""BUG-035 probe audit: every cold-fixture load the probe started reached the server completely.

For each `run=bug035…` id since the start file: exactly one /cold.html document, its allowed
cross-site frame (/ok/frame.html) and that frame's own image (/ok/frame-inner.gif), and no
blocked /ads/ or /track/ request. A frame document without its inner image is the historical
BUG-035 signature: the frame was fetched but its content process never parsed it.
"""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def audit(rows, since):
    """Returns (probe load count, [(run, reason), …] for incomplete loads)."""
    runs = {}
    for row in rows:
        run = parse_qs(urlsplit(row["path"]).query).get("run", [""])[0]
        if row["t"] >= since and run.startswith("bug035"):
            runs.setdefault(run, []).append(urlsplit(row["path"]).path)
    # Frameless "away" pages (scriptlet.html) are navigation steps, not probe loads.
    loads = {run: paths for run, paths in runs.items() if "/cold.html" in paths}
    failed = []
    for run, paths in sorted(loads.items()):
        leaks = [p for p in paths if p.startswith(("/ads/", "/track/"))]
        if (paths.count("/cold.html") != 1 or "/ok/frame.html" not in paths
                or "/ok/frame-inner.gif" not in paths or leaks):
            failed.append((run, f"documents={paths.count('/cold.html')} frame={'/ok/frame.html' in paths} "
                                f"frameInner={'/ok/frame-inner.gif' in paths} leaks={len(leaks)}"))
    return len(loads), failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--log", type=Path, default=Path("logs/fixtures/requests.jsonl"))
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in args.log.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    count, failed = audit(rows, since)
    for run, reason in failed:
        print(f"FAIL {run}: {reason}")
    print(f"{'PASS' if count and not failed else 'FAIL'}: {count} probe loads, {len(failed)} incomplete")
    return int(not count or bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
