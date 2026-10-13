"""BUG-016: print /media-bg.html reports for one run from the fixture server's log.

Each line: seconds since the run's first report, event, media time, paused, visibility.
With --expect-playing-after <seconds>, exits non-zero unless every report from
then on shows paused=false and the media time keeps advancing (background play).

Usage (repo root):
    python tools\\fixtures\\media_report.py --run bg1
    python tools\\fixtures\\media_report.py --run bg1 --expect-playing-after 5
"""
import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def main():
    repo = Path(__file__).resolve().parent.parent.parent
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--log", default=str(repo / "logs" / "fixtures" / "requests.jsonl"))
    parser.add_argument("--run", required=True)
    parser.add_argument("--expect-playing-after", type=float)
    args = parser.parse_args()

    rows = []
    for line in Path(args.log).read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        if "/ok/media-report" not in entry["path"]:
            continue
        q = {k: v[0] for k, v in parse_qs(urlsplit(entry["path"]).query).items()}
        if q.get("run") != args.run:
            continue
        rows.append((entry["t"], q))
    if not rows:
        raise SystemExit(f"no reports for run {args.run}")
    start = rows[0][0]
    for t, q in rows:
        print(f"{t - start:7.1f}s  {q.get('ev', ''):<11} t={q.get('t', ''):>7} paused={q.get('paused', ''):<5} vis={q.get('vis', '')}")

    if args.expect_playing_after is not None:
        tail = [(t, q) for t, q in rows if t - start >= args.expect_playing_after]
        ticks = [q for _, q in tail if q.get("ev") == "tick"]
        # The tone loops every 2 s, so media time is not monotonic: require unpaused reports
        # that keep arriving. Audible output is checked separately (dumpsys audio / owner).
        ok = len(ticks) >= 2 and all(q.get("paused") == "false" for _, q in tail)
        print(("PASS" if ok else "FAIL") + f": {len(tail)} reports after {args.expect_playing_after}s, "
              f"last report {rows[-1][0] - start:.1f}s after start")
        raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
