"""BUG-113 server evidence for PopupRulesTest: refused pop-ups never reach the fixture server.

Runs (see popup_fixtures.py): popdirect, poplink, popblank, popredirect and popprivate must have no
/popup-ad/ request; popredirect shows the hop arrived (the pop-up opened, then its redirect was
refused); popok loaded /popup-ok.html; popoff (Off for the opener's site) reached /popup-ad/direct."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

REFUSED = ("popdirect", "poplink", "popblank", "popredirect", "popprivate")


def audit(requests):
    def hits(run, path_prefix):
        return [r for r in requests
                if urlsplit(r.get("path", "")).path.startswith(path_prefix)
                and parse_qs(urlsplit(r["path"]).query).get("run") == [run]]

    failures = []
    for run in REFUSED + ("popok", "popoff"):
        if len(hits(run, "/popup-case.html")) < 1:
            failures.append(f"{run}: the opener page never loaded")
    for run in REFUSED:
        leaked = hits(run, "/popup-ad/")
        if leaked:
            failures.append(f"{run}: LEAK, the refused pop-up reached the server ({len(leaked)} request(s))")
    if not hits("popredirect", "/popup-hop"):
        failures.append("popredirect: the pop-up's first hop never arrived (nothing was tested)")
    if len(hits("popok", "/popup-ok.html")) != 1:
        failures.append("popok: the allowed pop-up did not load exactly once")
    if not hits("popoff", "/popup-ad/direct"):
        failures.append("popoff: with Off for the opener's site the pop-up should have opened")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", required=True, type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    log = Path("logs/fixtures/requests.jsonl")
    requests = [r for line in log.read_text(encoding="utf-8").splitlines()
                if line.strip() and (r := json.loads(line)).get("t", 0) >= since]
    failures = audit(requests)
    for failure in failures:
        print("FAIL", failure)
    print("PASS: 5 refused pop-ups never reached the server; allowed and Off controls opened" if not failures else "FAIL")
    raise SystemExit(bool(failures))


if __name__ == "__main__":
    main()
