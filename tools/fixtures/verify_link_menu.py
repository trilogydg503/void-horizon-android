"""Audit PageContextMenuTest (Slice 2) from context_server.py's own log (no phone state).

Request-level facts the page cannot fake for the test:
  - Every long-press reached the page (its contextmenu beacon).
  - "Open in new tab" loaded nothing until the tab was selected (the test waits 2 s first),
    and sent no Referer; it used the normal cookie jar.
  - "Open in private tab" sent no Referer and none of the normal tab's cookies.
  - Copy, Cancel, Back, tab switches, javascript:/data: targets and a page that cancels
    contextmenu opened nothing; a javascript: link never ran.
  - "Open image in new tab" loaded the image as a document exactly once.
  - Audio kept playing through the menu and a background open, and that tab never loaded.

Usage (repo root):
    python tools\\fixtures\\verify_link_menu.py --since-file logs\\context-start.txt
"""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path

PRESSED = ["cm-open", "cm-private", "cm-copy", "cm-mailto", "cm-cross", "cm-long", "cm-switch",
           "cm-none-js", "cm-none-dataimage", "cm-none-blocked", "cm-image", "cm-imagelink"]
NOTHING_OPENED = ["cm-copy", "cm-mailto", "cm-cross", "cm-long", "cm-switch",
                  "cm-none-js", "cm-none-dataimage", "cm-none-blocked", "cm-imagelink", "cm-media"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--log", default="logs/fixtures/context.jsonl", type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in args.log.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    rows = [r for r in rows if r.get("t", 0) >= since]
    results = []

    def check(name, ok, detail):
        results.append(ok)
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")

    def reports(run, case):
        return [r for r in rows if r["path"] == "/ok/report" and r["run"] == run and r["case"] == case]

    def landings(run):
        return [r for r in rows if r["path"] == "/landing.html" and r["run"] == run]

    for run in PRESSED:
        seen = [r["value"] for r in reports(run, "contextmenu")]
        want = "blocked" if run == "cm-none-blocked" else "seen"
        check(f"{run} press", bool(seen) and all(v == want for v in seen), f"contextmenu={seen}")

    opened = landings("cm-open")
    press = reports("cm-open", "contextmenu")
    waited = opened[0]["t"] - press[-1]["t"] if opened and press else 0.0
    check("cm-open", len(opened) == 1 and opened[0]["cookie"] and not opened[0]["referer"] and waited >= 2.0,
          f"landings={len(opened)} cookie={[r['cookie'] for r in opened]} referer={[r['referer'] for r in opened]} "
          f"loaded {waited:.1f} s after the long-press (selected after 2 s)")

    private = landings("cm-private")
    check("cm-private", len(private) == 1 and not private[0]["cookie"] and not private[0]["referer"],
          f"landings={len(private)} cookie={[r['cookie'] for r in private]} referer={[r['referer'] for r in private]}")

    for run in NOTHING_OPENED:
        found = landings(run)
        check(f"{run} opened nothing", not found, f"landings={len(found)}")
    check("cm-none-js never ran", not reports("cm-none-js", "js"), f"js reports={len(reports('cm-none-js', 'js'))}")

    image_docs = [r for r in rows if r["path"] == "/img.png" and r["run"] == "cm-image" and r["dest"] == "document"]
    check("cm-image", len(image_docs) == 1 and not image_docs[0]["referer"], f"image documents={len(image_docs)}")

    playing = re.compile(r"^t=([0-9.]+) paused=(true|false)$")
    media = [playing.match(r["value"]) for r in reports("cm-media", "media")]
    media = [(float(m.group(1)), m.group(2)) for m in media if m]
    longest = max((t for t, _ in media), default=0.0)
    check("cm-media", bool(media) and all(p == "false" for _, p in media) and longest >= 5.0,
          f"{len(media)} reports, never paused={all(p == 'false' for _, p in media)}, reached {longest:.1f} s")

    return 0 if results and all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
