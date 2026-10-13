"""BUG-005: audit the scriptlet fixture reports in the fixture server's own log.

Each /scriptlet.html load sends /ok/scriptlet-report?run=<id>&state=<...> to the
third-party server. Expected per run (ScriptletTest):
  scriptleton, scriptletprivate, scriptletbackon  -> ad fields absent, video kept
  scriptletoff                                    -> ad fields present (site Off)

Usage (repo root, after the phone test):
    python tools\\fixtures\\verify_scriptlets.py --since-file logs\\scriptlet-start.txt
"""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

REMOVED = "set=absent prune=absent video=kept/kept"
UNTOUCHED = "set=present prune=present video=kept/kept"
EXPECTED = {
    "scriptleton": REMOVED,
    "scriptletprivate": REMOVED,
    "scriptletbackon": REMOVED,
    "scriptletoff": UNTOUCHED,
}


def main():
    repo = Path(__file__).resolve().parent.parent.parent
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--log", default=str(repo / "logs" / "fixtures" / "requests.jsonl"))
    parser.add_argument("--since-file", required=True, help="file holding an ISO timestamp (Get-Date -Format o)")
    args = parser.parse_args()
    since = datetime.fromisoformat(Path(args.since_file).read_text(encoding="utf-8-sig").strip()).timestamp()

    seen = {}
    for line in Path(args.log).read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        if entry["t"] < since or "/ok/scriptlet-report" not in entry["path"]:
            continue
        query = parse_qs(urlsplit(entry["path"]).query)
        seen.setdefault(query.get("run", [""])[0], []).append(query.get("state", [""])[0])

    failed = False
    for run, want in EXPECTED.items():
        states = seen.get(run, [])
        ok = bool(states) and all(s == want for s in states)
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} {run}: reports={len(states)} states={sorted(set(states))} want='{want}'")
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
