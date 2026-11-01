"""Require rendered-text, locked-viewport and uninterrupted-media server evidence."""
import argparse
from datetime import datetime
import json
import math
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

DOCUMENTS = {"display-text": 2, "display-normal": 1, "display-private": 1, "display-zoom": 2}


def audit(rows):
    errors = []
    groups = {}
    for row in rows:
        url = urlsplit(row["path"])
        query = parse_qs(url.query)
        run = query.get("run", [""])[0]
        if not run.startswith("display-"):
            continue
        if run not in {*DOCUMENTS, "display-audio"}:
            errors.append("unknown display scenario")
        if row.get("status") != 200 or row.get("method") != "GET":
            errors.append("unsuccessful display control request")
        groups.setdefault((run, url.path), []).append((row, query))
    def get(run, path):
        return groups.get((run, path), [])
    for run, count in DOCUMENTS.items():
        if len(get(run, "/display/page.html")) != count:
            errors.append(f"{run}: wrong document count (settings must not auto-reload)")
        reports = get(run, "/ok/page-display-report")
        try:
            heights = [float(q["h"][0]) for _, q in reports]
            scales = [float(q["scale"][0]) for _, q in reports]
            if any(not math.isfinite(n) or n <= 0 for n in heights + scales):
                errors.append("invalid display dimensions")
            if not heights or any(q.get("value") != ["keep this form"] for _, q in reports):
                errors.append(f"{run}: missing dimensions or changed form")
            if run == "display-text" and (not any(abs(h - 20) < 2 for h in heights) or not any(abs(h - 30) < 2 for h in heights)):
                errors.append("missing rendered 100% / 150% text evidence")
            if run in {"display-normal", "display-private"} and (not heights or any(abs(h - 40) > 2 for h in heights)):
                errors.append("200% text did not reach both browsing modes")
            if run == "display-zoom" and (not scales or abs(scales[0] - 1) > .05 or max(scales) <= 1.2 or abs(scales[-1] - 1) > .05):
                errors.append("missing locked/enabled/reset zoom evidence")
        except (KeyError, ValueError, IndexError):
            errors.append("malformed display dimensions")
    media = get("display-audio", "/media-bg.html")
    reports = get("display-audio", "/ok/media-report")
    playing = [r for r, q in reports if q.get("ev") == ["playing"]]
    ticks = [r for r, q in reports if q.get("ev") == ["tick"] and q.get("paused") == ["false"]]
    if len(media) != 1 or not playing or len(ticks) < 2:
        errors.append("missing continuous playing media or extra media navigation")
    allowed_paths = {"/display/page.html", "/ok/page-display-report", "/media-bg.html", "/ok/tone.wav", "/ok/media-report"}
    if any(path not in allowed_paths for _, path in groups):
        errors.append("unexpected display request")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", required=True, type=Path)
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [row for line in Path("logs/fixtures/requests.jsonl").read_text(encoding="utf-8-sig").splitlines()
            if line.strip() and (row := json.loads(line))["t"] >= since]
    errors = audit(rows)
    for error in errors:
        print("FAIL", error)
    if not errors:
        print("PASS rendered text in both modes, actual zoom override/reset, exact navigation counts, continuous playing media")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
