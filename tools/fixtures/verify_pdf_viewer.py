"""PDF rendering/actions are native; the server proves arrivals, no re-fetch and media ticks."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

DOCUMENTS = {
    "pdf-probe": "/pdf/inline.pdf", "pdf-save": "/pdf/inline.pdf",
    "pdf-private": "/pdf/inline.pdf", "pdf-attachment": "/pdf/attachment.pdf",
    "pdf-navigation": "/pdf/inline.pdf", "pdf-media": "/pdf/inline.pdf",
}


def audit(rows, focused_actions=False):
    errors = []
    parsed = [(r, urlsplit(r["path"])) for r in rows]
    def hits(run, path=None):
        return [r for r, u in parsed if parse_qs(u.query).get("run") == [run] and (path is None or u.path == path)]
    expected = dict(DOCUMENTS)
    if focused_actions:
        expected.pop("pdf-probe")
    for run, path in expected.items():
        documents = hits(run, path)
        if len(documents) != 1 or any(r.get("status") != 200 or r.get("method") != "GET" for r in documents):
            errors.append(f"{run}: expected exactly one PDF request; saving must not re-fetch")
    if hits("pdf-blocked"):
        errors.append("blocked PDF reached the server")
    if len(hits("pdf-block-control", "/pdf/start.html")) != 1:
        errors.append("missing positive Shield binding control")
    if len(hits("pdf-navigation", "/pdf/start.html")) not in (1, 2):
        errors.append("missing or repeated navigation control (one optional cache revalidation)")
    media = hits("pdf-audio", "/media-bg.html")
    if len(media) != 1:
        errors.append("media control document count changed")
    ticks = []
    playing = False
    pdf = hits("pdf-media", "/pdf/inline.pdf")
    for row in hits("pdf-audio", "/ok/media-report"):
        query = parse_qs(urlsplit(row["path"]).query)
        playing |= query.get("ev") == ["playing"]
        if pdf and row["t"] > pdf[0]["t"] and query.get("ev") == ["tick"] and query.get("paused") == ["false"]:
            ticks.append(row)
    if not playing or len(ticks) < 2:
        errors.append("insufficient server-observed playback while viewing PDF")
    allowed_runs = set(expected) | {"pdf-navigation", "pdf-audio", "pdf-blocked", "pdf-block-control"}
    for _, url in parsed:
        run = parse_qs(url.query).get("run", [""])[0]
        if run.startswith("pdf-") and run not in allowed_runs:
            errors.append("unexpected PDF scenario")
        if run in expected and url.path not in {expected[run], "/pdf/start.html" if run == "pdf-navigation" else expected[run]}:
            errors.append("unexpected request in PDF scenario")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", required=True, type=Path)
    parser.add_argument("--focused-actions", action="store_true")
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()
    rows = [row for line in Path("logs/fixtures/requests.jsonl").read_text(encoding="utf-8-sig").splitlines()
            if line.strip() and (row := json.loads(line))["t"] >= since]
    errors = audit(rows, args.focused_actions)
    for message in errors:
        print("FAIL", message)
    if not errors:
        print("PASS native PDF arrivals, no save re-fetch, blocked PDF absent, navigation and playing media controls")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
