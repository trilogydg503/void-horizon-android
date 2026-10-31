"""YouTube Y2: audit YouTubeVideoAdsTest in the fixture server's own log.

Each /scriptlet.html load sends /ok/scriptlet-report?run=<id>&state=<...> to the third-party
server. Expected per run:
  ytads-on, ytads-backon                              -> ad fields absent (setting on)
  ytads-off, ytads-private-off, ytads-restart-off     -> ad fields present (setting off,
                                                         also in a private tab and after a
                                                         Shield restart, from the saved INIT)
  ytads-media  /media-bg.html loaded exactly once (no reload), playback advanced across the
               switch (two distinct unpaused ticks) and exactly one pause (the test's Stop)

Usage (repo root, after the phone test):
    python tools\\fixtures\\verify_youtube_video_ads.py --since-file logs\\<run>\\start.txt
"""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

REMOVED = "set=absent prune=absent video=kept/kept"
UNTOUCHED = "set=present prune=present video=kept/kept"
EXPECTED = {
    "ytads-on": REMOVED,
    "ytads-off": UNTOUCHED,
    "ytads-private-off": UNTOUCHED,
    "ytads-restart-off": UNTOUCHED,
    "ytads-backon": REMOVED,
}


def audit(requests):
    failures = []
    seen = {}
    for entry in requests:
        if "/ok/scriptlet-report" not in entry.get("path", ""):
            continue
        query = parse_qs(urlsplit(entry["path"]).query)
        seen.setdefault(query.get("run", [""])[0], []).append(query.get("state", [""])[0])
    for run, want in EXPECTED.items():
        states = seen.get(run, [])
        if not states or any(s != want for s in states):
            failures.append(f"{run}: reports={len(states)} states={sorted(set(states))} want='{want}'")
    media = [r for r in requests if parse_qs(urlsplit(r.get("path", "")).query).get("run") == ["ytads-media"]]
    if sum(urlsplit(r["path"]).path == "/media-bg.html" for r in media) != 1:
        failures.append("ytads-media: page loaded other than exactly once")
    events = [parse_qs(urlsplit(r["path"]).query) for r in media if "/ok/media-report" in r["path"]]
    ticks = [float(q["t"][0]) for q in events if q.get("ev") == ["tick"] and q.get("paused") == ["false"]]
    if len(set(ticks)) < 2 or sum(q.get("ev") == ["pause"] for q in events) != 1:
        failures.append("ytads-media: no advancing playback or unexpected pauses")
    return failures


def main():
    repo = Path(__file__).resolve().parent.parent.parent
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--log", default=str(repo / "logs" / "fixtures" / "requests.jsonl"))
    parser.add_argument("--since-file", required=True, help="file holding an ISO timestamp (Get-Date -Format o)")
    args = parser.parse_args()
    since = datetime.fromisoformat(Path(args.since_file).read_text(encoding="utf-8-sig").strip()).timestamp()
    requests = [e for line in Path(args.log).read_text(encoding="utf-8").splitlines()
                if line.strip() and (e := json.loads(line)).get("t", 0) >= since]
    failures = audit(requests)
    for failure in failures:
        print("FAIL", failure)
    print("PASS: 5 scriptlet runs and switch-during-playback" if not failures else "FAIL")
    raise SystemExit(bool(failures))


if __name__ == "__main__":
    main()
