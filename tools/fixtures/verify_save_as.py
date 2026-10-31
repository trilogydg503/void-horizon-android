"""Audit SaveAsDownloadsTest (Slice 10b) from the fixture server's own log.

- Every run's /download/held.bin was requested exactly once (Gecko's own request; the
  picker step never re-fetches).
- vhsaveas, vhsaveaspriv (a place was picked): the transfer ended "complete", all 16 MiB sent.
- vhsaveascancel (picker Cancel), vhsaveaslimit (time limit), vhsaveasend (last private tab
  closed): the browser closed the response, so the transfer ended "aborted" before 16 MiB.
  vhsaveaslimit waits 25 s, longer than the 19 s the fixture needs to send everything, so
  "aborted" there also shows the unread response was held (GeckoView suspends the channel
  until the app reads), not buffered without bound while the picker was open.

Usage (repo root):
    python tools\\fixtures\\verify_save_as.py --since-file logs\\save-as-start.txt
"""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

SIZE = 16 * 1024 * 1024
COMPLETE = ["vhsaveas", "vhsaveaspriv"]
ABORTED = ["vhsaveascancel", "vhsaveaslimit", "vhsaveasend"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--log", default="logs/fixtures/requests.jsonl", type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in args.log.read_text(encoding="utf-8-sig").splitlines() if line.strip()]

    def hits(run, path):
        return [r for r in rows if r["t"] >= since and urlsplit(r["path"]).path == path
                and parse_qs(urlsplit(r["path"]).query).get("run") == [run]]

    failed = False
    for run in COMPLETE + ABORTED:
        requests = hits(run, "/download/held.bin")
        ends = hits(run, "/_transfer_end")
        want = "complete" if run in COMPLETE else "aborted"
        end = ends[-1] if ends else {}
        sent_ok = end.get("sent") == SIZE if want == "complete" else 0 <= end.get("sent", -1) < SIZE
        ok = len(requests) == 1 and len(ends) == 1 and end.get("transfer") == want and sent_ok
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} {run}: requests={len(requests)} (want 1), "
              f"transfer={end.get('transfer')} (want {want}), sent={end.get('sent')}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
