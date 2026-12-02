"""BUG-115 server evidence for PrivateWindowRefusalTest.

Runs (see popup_fixtures.py): pwintent, pwonion, pwi2p and pwblank each stored a secret on the private storage
page (<run>set), loaded their opener page, and then read the same key from a fresh private tab (<run>fresh).
pwblank's window was sent to /popup-ad/blank, which Horizon Shield refuses inside the pop-up: no /popup-ad/
request may arrive. pwnormal (a normal tab) loaded its opener. The storage results themselves are asserted by
the test; this checks the server saw each step, so a skipped step cannot pass."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

PRIVATE = ("pwintent", "pwonion", "pwi2p", "pwblank")


def audit(requests):
    def hits(run, path_prefix):
        return [r for r in requests
                if urlsplit(r.get("path", "")).path.startswith(path_prefix)
                and parse_qs(urlsplit(r["path"]).query).get("run") == [run]]

    failures = []
    for run in PRIVATE:
        if not hits(run + "set", "/private/storage.html"):
            failures.append(f"{run}: the secret was never stored")
        if not hits(run, "/popup-case.html"):
            failures.append(f"{run}: the opener page never loaded")
        if not hits(run + "fresh", "/private/storage.html"):
            failures.append(f"{run}: the fresh private tab never checked storage")
    if hits("pwblank", "/popup-ad/"):
        failures.append("pwblank: LEAK, the refused pop-up reached the server")
    if not hits("pwnormal", "/popup-case.html"):
        failures.append("pwnormal: the opener page never loaded")
    if not hits("pwhop", "/popup-hop-i2p"):
        failures.append("pwhop: the pop-up's first hop never arrived (nothing was tested)")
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
    print("PASS: 4 private window refusals ran every step; the blank pop-up's ad never arrived"
          if not failures else "FAIL")
    raise SystemExit(bool(failures))


if __name__ == "__main__":
    main()
