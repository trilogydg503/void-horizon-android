"""Server-side audit for FilterUpdateTest (in-app list updates).

Reads logs/fixtures/requests.jsonl (8711/8712) and logs/fixtures/list-requests.jsonl
(8714) from --since-file (ISO time written before the run) and checks:

  * marker pages: every /update-marker-<V>/ image the page expected to be blocked never
    reached the server; every one expected to load did; the fixture ad never arrived;
    the allowed control did (it carries the expectations ev/ep)
  * list downloads: GET only, no Cookie and no Referer header on any /lists/ request
  * media during an update (run fumedia): no pause event until the final Stop, and
    playback ticks kept advancing after the update's list download

Usage: python tools\\fixtures\\verify_filter_updates.py --since-file logs\\fu-start.txt
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

REPO = Path(__file__).resolve().parent.parent.parent


def rows(path, since):
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if row.get("t", 0) >= since:
            out.append(row)
    return out


def query(row):
    return {k: v[0] for k, v in parse_qs(urlsplit(row["path"]).query).items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since-file", required=True, type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    fixtures = rows(REPO / "logs" / "fixtures" / "requests.jsonl", since)
    lists = rows(REPO / "logs" / "fixtures" / "list-requests.jsonl", since)
    failures = []

    controls = [r for r in fixtures if query(r).get("case") == "fu-ok"]
    if not controls:
        failures.append("no marker page control requests found (did the tests run?)")
    for control in controls:
        q = query(control)
        run = q.get("run", "")
        hits = [r for r in fixtures if query(r).get("run") == run]
        for key, expect in (("v", q.get("ev")), ("prev", q.get("ep"))):
            version = q.get(key) or "none"
            arrived = any(f"/update-marker-{version}/" in r["path"] for r in hits)
            if expect == "b" and arrived:
                failures.append(f"{run}: update-marker-{version} reached the server but should be blocked")
            if expect == "a" and not arrived:
                failures.append(f"{run}: update-marker-{version} never arrived but should load")
        es = q.get("es")
        if es in ("a", "b"):
            arrived = any("/strict/1-popupally-pro-code.js/" in r["path"] for r in hits)
            if es == "b" and arrived:
                failures.append(f"{run}: the Strict marker reached the server but Strict should block it")
            if es == "a" and not arrived:
                failures.append(f"{run}: the Strict marker never arrived but Balanced should allow it")
        if any(query(r).get("case") == "fu-ad" for r in hits):
            failures.append(f"{run}: the fixture ad reached the server")
        print(f"marker run {run}: v={q.get('v') or '-'} expect {q.get('ev')}, prev={q.get('prev') or '-'} expect {q.get('ep')}")

    list_rows = [r for r in lists if r.get("path", "").startswith("/lists/")]
    for r in list_rows:
        if r.get("method") != "GET" or r.get("cookie_present") or r.get("referer_present"):
            failures.append(f"list request {r['path']}: method={r.get('method')} cookie={r.get('cookie_present')} "
                            f"referer={r.get('referer_present')}")
    # Slice 7b: Fanboy's Annoyance List is downloaded only while Strict is on (StrictModeTest).
    strict_scenarios = {"ok-209901010013", "ok-209901010023"}
    for r in list_rows:
        if r.get("file") == "fanboy-annoyance.txt" and r.get("scenario") not in strict_scenarios:
            failures.append(f"Fanboy's list requested in a Balanced update ({r.get('scenario')})")
    for scenario in strict_scenarios & {r.get("scenario") for r in list_rows}:
        if not any(r.get("file") == "fanboy-annoyance.txt" for r in list_rows if r.get("scenario") == scenario):
            failures.append(f"{scenario}: the Strict update did not download Fanboy's list")
    scenarios = sorted({r.get("scenario") for r in list_rows})
    print(f"list requests: {len(list_rows)} across {len(scenarios)} scenario(s); none carried a Cookie or Referer"
          if list_rows and not any("list request" in f for f in failures) else f"list requests: {len(list_rows)}")

    media = sorted((r for r in fixtures if query(r).get("run") == "fumedia" and "/ok/media-report" in r["path"]),
                   key=lambda r: r["t"])
    if media:
        update = [r["t"] for r in list_rows if r.get("scenario") == "ok-209901010007"]
        events = [(r["t"], query(r)) for r in media]
        started = next((t for t, q in events if q.get("ev") == "started"), None)
        pauses = [t for t, q in events if q.get("ev") == "pause"]
        if started is None:
            failures.append("fumedia: playback never started")
        elif len(pauses) != 1:
            failures.append(f"fumedia: expected exactly one pause (the final Stop), saw {len(pauses)}")
        elif not update or not (started < update[0] < pauses[0]):
            failures.append("fumedia: the list download did not happen while the tone was playing")
        else:
            ticks = [(t, float(q.get("t", "0"))) for t, q in events
                     if q.get("ev") == "tick" and q.get("paused") == "false" and update[0] < t < pauses[0]]
            # The tone loops (6 s), so position wraps: require ticks whose positions differ.
            positions = [p for _, p in ticks]
            if len(ticks) < 2 or len(set(positions)) < 2:
                failures.append(f"fumedia: playback did not advance during/after the update ({len(ticks)} ticks)")
            else:
                print(f"media: playing through the update; {len(ticks)} unpaused ticks at positions "
                      f"{', '.join(f'{p:.1f}' for p in positions)} s; one pause at Stop")

    for f in failures:
        print("FAIL " + f)
    print("PASS" if not failures else f"FAIL ({len(failures)})")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
