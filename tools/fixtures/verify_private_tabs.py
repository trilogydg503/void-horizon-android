"""Audit private-tab fixture requests and synthetic server-side cookies; no real browsing data."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--log", type=Path, default=Path("logs/fixtures/requests.jsonl"))
    parser.add_argument("--death", action="store_true")
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    runs = {}
    for line in args.log.read_text(encoding="utf-8-sig").splitlines():
        row = json.loads(line)
        parts = urlsplit(row["path"])
        query = parse_qs(parts.query)
        run = query.get("run", [""])[0]
        if row["t"] >= since and run.startswith("priv"):
            runs.setdefault(run, []).append((parts.path, query, row))
    fail = not runs
    found = set()
    for run, rows in runs.items():
        if not any(p == "/private/storage.html" for p, _, _ in rows):
            continue
        documents = [(q, r) for p, q, r in rows if p == "/private/storage.html"]
        reports = [q.get("state", [""])[0] for p, q, _ in rows if p == "/ok/private-report"]
        leaks = [p for p, _, _ in rows if p.startswith(("/ads/", "/track/"))]
        allowed = any(p == "/ok/photo.gif" for p, _, _ in rows)
        # BUG-048: recovery reloads once in a replacement session; the page may not report again.
        recover = run.endswith("recover")
        if recover:
            ok = len(documents) == 2 and 1 <= len(reports) <= 2 and not leaks and allowed
            # The first load set the private cookie; the reload must arrive without it (new context).
            ok &= documents[1][1].get("private_cookie") == "empty"
        else:
            ok = len(documents) == 1 and len(reports) == 1 and not leaks and allowed
        if reports:
            reported = reports[0].split()[0].removeprefix("cookie=")
            ok &= documents[0][1].get("private_cookie") == reported
        for suffix in ("normal", "first", "fresh", "kept", "second", "remaining", "remainingpopup", "unsaved", "recover"):
            if run.endswith(suffix):
                found.add(suffix)
        if run.endswith("fresh"):
            ok &= reports == ["cookie=empty storage=empty now=empty/empty"]
        if run.endswith("kept"):
            ok &= reports == ["cookie=normal storage=normal now=normal/normal"]
        fail |= not ok
        print(f"{'PASS' if ok else 'FAIL'} {run}: documents={len(documents)} reports={len(reports)} leaks={len(leaks)} allowed={allowed} cookie={documents[0][1].get('private_cookie', 'missing')}")
    required = {"fresh"} if args.death else {"normal", "first", "fresh", "kept", "second", "remaining", "remainingpopup", "unsaved", "recover"}
    if not required <= found:
        print("FAIL missing scenarios: " + ", ".join(sorted(required - found)))
        fail = True
    return int(fail)


if __name__ == "__main__":
    raise SystemExit(main())
