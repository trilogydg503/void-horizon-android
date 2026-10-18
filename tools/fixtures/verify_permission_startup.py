"""BUG-054: queued documents arrive only after the explicit permission-retry checkpoint."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", type=Path, required=True)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in Path("logs/fixtures/requests.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    failed = False
    for case in ("error", "timeout", "null", "throw", "address"):
        run = "permissionstartup" + case
        hits = [r for r in rows if r["t"] >= since and parse_qs(urlsplit(r["path"]).query).get("run") == [run]]
        checkpoints = [r for r in hits if urlsplit(r["path"]).path == "/ok/permission-startup/checkpoint"]
        documents = [r for r in hits if urlsplit(r["path"]).path == "/cold.html"]
        leaks = [r for r in hits if urlsplit(r["path"]).path.startswith(("/ads/", "/track/"))]
        controls = {urlsplit(r["path"]).path for r in hits}
        ok = (len(checkpoints) == len(documents) == 1 and documents[0]["t"] > checkpoints[0]["t"] and
              not leaks and {"/ok/allowed.js", "/ok/photo.gif", "/ok/data.json", "/ok/frame.html"} <= controls)
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} {run}: checkpoints={len(checkpoints)}, documents={len(documents)}, leaks={len(leaks)}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
