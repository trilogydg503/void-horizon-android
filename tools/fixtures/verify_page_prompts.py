"""Audit PagePromptsTest (BUG-078) from prompt_server.py's own log (no phone state).

Each run's page reports what it observed through GET /ok/report; this checks those values,
plus request-level facts the page cannot fake for the test:
  - Stay on a leave warning sent no request for the next page; Leave sent exactly one.
  - Cancel on "send the form again" sent no POST; Send again sent exactly one more.
  - HTTP sign-in: credentials arrived only after the dialog (wrong, then right), and the
    private tab never sent the normal tab's sign-in.
  - Audio advanced while its page's dialog was open.

Usage (repo root):
    python tools\\fixtures\\verify_page_prompts.py --since-file logs\\prompts-start.txt
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

EXPECTED = {
    "pr-alert": ("alert", "returned"),
    "pr-confirm-ok": ("confirm", "true"),
    "pr-confirm-cancel": ("confirm", "false"),
    "pr-back": ("confirm", "false"),
    "pr-prompt": ("prompt", "typed answer"),
    "pr-prompt-cancel": ("prompt", "null"),
    "pr-flood": ("flood", "returned 3"),
    "pr-long": ("long", "returned"),
    "pr-select": ("select", "three"),
    "pr-multi": ("multi", "red+green"),
    "pr-time": ("time", "empty"),
    "pr-month": ("month", "2026-11"),
    "pr-week": ("week", "2026-W45"),
    "pr-datetime": ("datetime", "2026-10-30T21:45"),
    "pr-color": ("color", "#12ab34"),
    "prs-time": ("time", "empty"),
    "prs-month": ("month", "2026-11"),
    "prs-week": ("week", "2026-W45"),
    "prs-datetime": ("datetime", "2026-10-30T21:45"),
    "prs-color": ("color", "#12ab34"),
    "pr-file": ("file", "upload-fixture.txt|17|VH upload fixture"),
    "pr-file-cancel": ("file", "cancel"),
    "pr-files": ("file", "a.txt|5|first;b.txt|6|second"),
    "pr-background": ("background", "true"),
    "pr-frame": ("frame", "returned"),
    "pr-share": ("share", "ok"),
    "pr-share-private": ("share", "ok"),
    "pr-share-credentials": ("share", "DataError"),
    "pr-share-late": ("share", "AbortError"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--log", default="logs/fixtures/prompts.jsonl", type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [json.loads(line) for line in args.log.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    rows = [r for r in rows if r.get("t", 0) >= since]
    results = []

    def check(name, ok, detail):
        results.append(ok)
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")

    def reports(run, case=None):
        return [r["value"] for r in rows if r["path"] == "/ok/report" and r["run"] == run and (case is None or r["case"] == case)]

    for run, (case, value) in EXPECTED.items():
        seen = reports(run, case)
        check(run, bool(seen) and seen[-1] == value, f"{case}={seen[-1] if seen else 'no report'}")

    for run in ("pr-date", "prs-date"):  # prs: the app turned sideways (BUG-124)
        dates = reports(run, "date")
        check(run, dates[-2:] == ["2026-10-29", "empty"], f"date reports={dates}")

    unload = [r for r in rows if r["run"] == "pr-unload-next" and r["path"] == "/landing.html"]
    check("pr-unload", reports("pr-unload", "unload")[-1:] == ["armed"] and len(unload) == 1,
          f"armed={reports('pr-unload', 'unload')[-1:]} landing documents={len(unload)} (Stay sends none, Leave one)")

    post_runs = sorted({r["run"] for r in rows if r["run"].startswith("pr-post-")})
    if post_runs:
        posts = [r for r in rows if r["run"] == post_runs[-1] and r["method"] == "POST"]
        check("pr-post", len(posts) == 2, f"POSTs={len(posts)} (submit 1, Cancel 0, Send again 1)")
    else:
        check("pr-post", False, "no run")

    auth = [r.get("auth") for r in rows if r["run"] == "pr-auth" and r["path"] == "/auth.html"]
    first_credentials = next((i for i, a in enumerate(auth) if a != "none"), len(auth))
    check("pr-auth", auth.count("ok") == 1 and "wrong" in auth and first_credentials >= 2 and auth[-1] == "ok",
          f"arrivals={auth}")
    private = [r.get("auth") for r in rows if r["run"] == "pr-auth-private" and r["path"] == "/auth.html"]
    check("pr-auth-private", bool(private) and all(a == "none" for a in private), f"arrivals={private}")

    media = reports("pr-media", "media")
    state, _, advanced = (media[-1] if media else "none 0").partition(" ")
    try:
        moved = float(advanced)
    except ValueError:
        moved = 0.0
    check("pr-media", state == "playing" and moved >= 2.5, f"{media[-1] if media else 'no report'}")

    return 0 if results and all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
