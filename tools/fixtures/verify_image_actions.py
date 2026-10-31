"""Audit ImageActionsTest (Slice 10a) from context_server.py's own log (no phone state).

Request-level facts the app cannot fake for the test:
  - Each app image fetch arrived exactly once, without the fixture cookie and without a
    Referer (owner decision 2026-10-31: anonymous), next to the page's own image load,
    which did carry the cookie (so the cookie really was there to leak).
  - What Shield blocks never arrived: /beacon.js directly and as a redirect's second hop.
  - A redirect was followed one hop at a time; a redirect loop stopped after 5 redirects.
  - An address that needs plain HTTP to another host was never requested.

Usage (repo root):
    python tools\\fixtures\\verify_image_actions.py --since-file logs\\image-actions-start.txt
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

# run -> (path, case) of the one anonymous app fetch expected
APP_FETCHES = {
    "ia-dl": ("/img.png", "image"),
    "ia-copy": ("/img.png", "image"),
    "ia-private": ("/img.png", "image"),
    "ia-signin": ("/pic/signin.png", "direct"),
    "ia-svg": ("/pic/drawing.svg", "direct"),
    "ia-big": ("/pic/big.png", "direct"),
    "ia-photo": ("/pic/photo", "direct"),
    "ia-waiting": ("/pic/ok.png", "direct"),
}
# Menu cases: the page's own image load (cookie present) proves the cookie existed.
PAGE_LOADS = ("ia-dl", "ia-copy", "ia-private")
REDIRECT_LIMIT = 5


def audit(rows):
    results = []

    def check(name, ok, detail):
        results.append((name, ok, detail))

    def arrivals(run, path=None, case=None):
        return [r for r in rows if r.get("run") == run and r["path"] != "/ok/report"
                and (path is None or r["path"] == path) and (case is None or r.get("case") == case)]

    for run, (path, case) in APP_FETCHES.items():
        hits = arrivals(run, path, case)
        anonymous = [r for r in hits if not r["cookie"]]
        check(f"{run} anonymous fetch", len(anonymous) == 1 and not anonymous[0]["referer"],
              f"anonymous={len(anonymous)} referer={[r['referer'] for r in anonymous]}")
    for run in PAGE_LOADS:
        page = [r for r in arrivals(run, "/img.png", "image") if r["cookie"]]
        check(f"{run} page image had the cookie", len(page) >= 1, f"page loads with cookie={len(page)}")

    for run in ("ia-blocked", "ia-redirect-blocked"):
        beacon = arrivals(run, "/beacon.js")
        check(f"{run} blocked never arrived", not beacon, f"/beacon.js arrivals={len(beacon)}")
    hop1 = arrivals("ia-redirect-blocked", "/pic/redirect", "hop1")
    check("ia-redirect-blocked first hop", len(hop1) == 1 and not hop1[0]["cookie"] and not hop1[0]["referer"],
          f"hop1={len(hop1)}")

    first = arrivals("ia-redirect", "/pic/redirect", "hop1")
    second = arrivals("ia-redirect", "/pic/ok.png", "hop2")
    check("ia-redirect followed once", len(first) == 1 and len(second) == 1 and
          not any(r["cookie"] or r["referer"] for r in first + second), f"hop1={len(first)} hop2={len(second)}")

    loop = arrivals("ia-loop", "/pic/loop")
    check("ia-loop stopped", len(loop) == REDIRECT_LIMIT + 1, f"arrivals={len(loop)} (want {REDIRECT_LIMIT + 1})")

    insecure = arrivals("ia-insecure")
    check("ia-insecure never requested", not insecure, f"arrivals={len(insecure)}")

    busy = arrivals("ia-busy")
    check("ia-busy second refused", [r["case"] for r in busy] == ["first"], f"cases={[r['case'] for r in busy]}")

    stray = [r for r in rows if str(r.get("run", "")).startswith("ia-") and r["path"] != "/ok/report"
             and r["cookie"] and r["path"] != "/img.png" and r["path"] != "/link.html"]
    check("no app fetch carried the cookie", not stray, f"{[(r['run'], r['path']) for r in stray]}")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--log", default="logs/fixtures/context.jsonl", type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in args.log.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    rows = [r for r in rows if r.get("t", 0) >= since]
    results = audit(rows)
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    return 0 if results and all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
