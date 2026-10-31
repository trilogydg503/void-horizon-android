r"""YouTube live canary: verdicts from the canary app's log (Layer 2).

Invoke-YouTubeCanary.ps1 streams the canary app's PID-scoped logcat (tags VHCanary and
VHEngine, `-v epoch`) to a file and writes a run metadata JSON (device, build, attempts and
each video's time window). This module turns that into per-video and overall verdicts:

  PASS          the video played (position advanced) and no ad was observed in this run
  FAIL          an ad was observed: player ad state, a visible ad element, or an ad request
                the page loaded (an ad endpoint missing from Shield's BLOCK log); or YouTube
                refused playback because of the ad blocker ("REFUSED: ...")
  INCONCLUSIVE  consent page, bot check, unavailable/error screen, player did not start,
                no probe samples. Never counted as PASS.

A PASS means "no ad seen in N plays", never "all ads blocked". URLs are reduced to host +
path; no query strings, cookies or page text are kept.

Usage (from the repo root):
  python tools\canary\canary_report.py --meta <run.json> --out <result.json> [--summary docs\YOUTUBE-CANARY.md]
Exit codes: 0 overall PASS, 1 FAIL, 2 INCONCLUSIVE, 3 audio-safety problem, 4 input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
ENDPOINTS = ROOT / "app" / "src" / "canary" / "assets" / "canary-probe" / "ad-endpoints.json"
LINE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s+\d+\s+\d+\s+[VDIWEF]\s+(VHCanary|VHEngine)\s*:\s(.*)$")
MIN_PLAYED_S = 15.0
INCONCLUSIVE_STATES = {
    "consent": "consent page shown (not clicked)",
    "bot": "bot check shown",
    "unavailable": "video unavailable",
    "error": "player error screen",
}
# Signal names the probe may report for YouTube's ad-blocker refusal; anything else is ignored.
REFUSAL_SIGNALS = ("enforcement-element", "ad-blocker-text")


def redact(url):
    """Host + path only, bounded; drops scheme, query, fragment and credentials."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return "invalid-url"
    return ((parts.hostname or "") + parts.path)[:120]


def parse_log(lines):
    """Returns events: {t, kind, ...} for SAMPLE, BLOCK, LISTS, UPDATE, PROBE_READY/FAILED."""
    events = []
    for raw in lines:
        m = LINE.match(raw.rstrip("\r\n"))
        if not m:
            continue
        t, tag, text = float(m.group(1)), m.group(2), m.group(3)
        if tag == "VHCanary":
            if text.startswith("SAMPLE "):
                try:
                    sample = json.loads(text[7:])
                except ValueError:
                    continue
                if isinstance(sample, dict):
                    events.append({"t": t, "kind": "sample", "sample": sample})
            elif text.startswith("LISTS "):
                try:
                    events.append({"t": t, "kind": "lists", "lists": [str(x)[:200] for x in json.loads(text[6:])][:8]})
                except ValueError:
                    continue
            elif text.startswith("PROBE_READY") or text.startswith("PROBE_FAILED"):
                events.append({"t": t, "kind": text.split(" ")[0].lower()})
        else:
            b = re.match(r"^BLOCK type=(\S+) url=(\S+)", text)
            u = re.match(r"^List update outcome=(\S*) reason=(\S*)", text)
            if b:
                events.append({"t": t, "kind": "block", "type": b.group(1)[:32], "url": redact(b.group(2))})
            elif u:
                events.append({"t": t, "kind": "update", "outcome": u.group(1)[:20], "reason": u.group(2)[:60]})
    return events


def load_patterns(path=ENDPOINTS):
    return [re.compile(p) for p in json.loads(path.read_text(encoding="utf-8"))["patterns"]]


def is_ad_endpoint(host_path, patterns):
    return any(p.search("https://" + host_path) for p in patterns)


def video_verdict(video_id, samples, blocks, patterns):
    """samples: the probe samples for this video's window; blocks: Shield BLOCK events in it."""
    blocked_paths = {b["url"] for b in blocks}
    ad_blocks = sorted({b["url"] for b in blocks if is_ad_endpoint(b["url"], patterns)})
    result = {
        "video": video_id,
        "samples": len(samples),
        "shield": {"blocked": len(blocks), "blockedAdEndpoints": len([b for b in blocks if is_ad_endpoint(b["url"], patterns)]),
                   "adEndpointPaths": ad_blocks[:20]},
    }
    if not samples:
        result.update(verdict="INCONCLUSIVE", reason="no probe samples (page or probe did not run)")
        return result
    detected = []
    refusal = sorted({r for s in samples if isinstance(s.get("refusal"), list)
                      for r in s["refusal"] if r in REFUSAL_SIGNALS})
    if refusal:
        # A refusal is a broken video, never INCONCLUSIVE (desktop BUG-128).
        detected.append({"how": "REFUSED: YouTube ad-blocker refusal", "signals": refusal})
    ad_state = [s for s in samples if s.get("ad")]
    if ad_state:
        detected.append({"how": "player ad state (#movie_player ad-showing/ad-interrupting)",
                         "samples": len(ad_state), "firstAtMs": ad_state[0].get("t")})
    elements = sorted({e for s in samples for e in s.get("adEls", [])})
    if elements:
        detected.append({"how": "visible ad element", "elements": elements})
    leaks = sorted({k for s in samples for k in s.get("leaks", []) if k not in blocked_paths})
    if leaks:
        detected.append({"how": "ad request allowed (page Resource Timing, not in Shield BLOCK log)", "requests": leaks[:20]})
    content = [s["pos"] for s in samples if not s.get("ad") and isinstance(s.get("pos"), (int, float)) and s["pos"] >= 0]
    advanced = round(max(content) - min(content), 1) if content else 0.0
    result["playback"] = {
        "advancedSeconds": advanced,
        "states": sorted({s.get("state", "error") for s in samples}),
    }
    if detected:
        result.update(verdict="FAIL", detectedBy=detected)
        return result
    for state, reason in INCONCLUSIVE_STATES.items():
        if state in result["playback"]["states"]:
            result.update(verdict="INCONCLUSIVE", reason=reason)
            return result
    if advanced < MIN_PLAYED_S:
        result.update(verdict="INCONCLUSIVE", reason=f"player did not play (position advanced {advanced} s < {MIN_PLAYED_S} s)")
        return result
    result.update(verdict="PASS")
    return result


def audio_problems(samples):
    """Sampled playing-but-audible media is an Audio is King problem, independent of ads."""
    loud = [s for s in samples if "pos" in s and not s.get("paused") and not s.get("muted")]
    return [f"{len(loud)} sample(s) of unmuted playback"] if loud else []


def overall(verdicts):
    if any(v == "FAIL" for v in verdicts):
        return "FAIL"
    if verdicts and all(v == "PASS" for v in verdicts):
        return "PASS"
    return "INCONCLUSIVE"


def evaluate_attempt(attempt, patterns):
    lines = Path(attempt["log"]).read_text(encoding="utf-8", errors="replace").splitlines()
    events = parse_log(lines)
    videos, safety = [], list(attempt.get("safety", []))
    for v in attempt["videos"]:
        start, end = v["start"], v["end"]
        window = [e for e in events if start <= e["t"] <= end]
        # A consent redirect has no video ID; it belongs to the video whose window it is in.
        samples = [e["sample"] for e in window if e["kind"] == "sample" and (
            e["sample"].get("v") == v["id"] or (e["sample"].get("host") == "consent.youtube.com" and "v" not in e["sample"]))]
        blocks = [e for e in window if e["kind"] == "block"]
        result = video_verdict(v["id"], samples, blocks, patterns)
        # Taps the script sent to the player's play button (media starts only on a user gesture).
        result["taps"] = int(v.get("taps") or 0)
        if v.get("screenshot"):
            result["screenshot"] = v["screenshot"]
        for problem in audio_problems(samples):
            safety.append(f"{v['id']}: {problem}")
        videos.append(result)
    lists = [e["lists"] for e in events if e["kind"] == "lists"]
    updates = [{"outcome": e["outcome"], "reason": e["reason"]} for e in events if e["kind"] == "update"]
    probe = "ready" if any(e["kind"] == "probe_ready" for e in events) else (
        "failed" if any(e["kind"] == "probe_failed" for e in events) else "missing")
    counts = {k: sum(1 for x in videos if x["verdict"] == k) for k in ("PASS", "FAIL", "INCONCLUSIVE")}
    return {"label": attempt.get("label", "run"), "probe": probe, "activeLists": lists[-1] if lists else [],
            "listUpdates": updates, "videos": videos, "counts": counts,
            "overall": overall([x["verdict"] for x in videos]), "safety": safety}


def merged_verdicts(attempts):
    """Video ID → verdict of the last attempt that played it."""
    merged = {}
    for attempt in attempts:
        for v in attempt["videos"]:
            merged[v["video"]] = v["verdict"]
    return merged


def summary_row(report):
    """Counts are the full first run; a rerun of its failed videos is noted with its own result."""
    first = report["attempts"][0]
    c = first["counts"]
    lists = "; ".join(first["activeLists"]) or "unknown"
    upd = first["listUpdates"][-1]["outcome"] if first["listUpdates"] else "none logged"
    verdict = first["overall"]
    if len(report["attempts"]) > 1:
        rerun = report["attempts"][-1]
        verdict += f"; rerun of {len(rerun['videos'])} after list refresh: {rerun['overall']}"
    cells = [
        report["date"], report["build"], report["engine"], f"{lists} (in-app update: {upd})",
        str(len(first["videos"])), str(c["PASS"]), str(c["FAIL"]), str(c["INCONCLUSIVE"]),
        verdict, report["label"],
    ]
    return "| " + " | ".join(x.replace("|", "/") for x in cells) + " |"


def build_report(meta, patterns):
    attempts = [evaluate_attempt(a, patterns) for a in meta["attempts"]]
    return {
        "date": meta["date"], "build": meta["build"], "engine": meta["engine"], "label": meta["label"],
        "device": meta.get("device", {}), "layer1": meta.get("layer1"), "listCache": meta.get("listCache"),
        "isolation": meta.get("isolation", {}), "attempts": attempts,
        # A rerun covers only the first run's failures: each video keeps its latest verdict.
        "overall": overall(list(merged_verdicts(attempts).values())),
        "firstRun": attempts[0]["overall"] if attempts else "INCONCLUSIVE",
        "note": "PASS means no ad was seen in these plays, not that every ad is blocked.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--meta", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--summary", type=Path, help="Markdown file whose table gets one appended row")
    args = parser.parse_args(argv)
    try:
        meta = json.loads(args.meta.read_text(encoding="utf-8-sig"))
        report = build_report(meta, load_patterns())
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}")
        return 4
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for attempt in report["attempts"]:
        print(f"{attempt['label']}: probe {attempt['probe']}, lists {attempt['activeLists'] or 'unknown'}")
        for v in attempt["videos"]:
            how = "; ".join(d["how"] for d in v.get("detectedBy", [])) or v.get("reason", "")
            print(f"  {v['video']}: {v['verdict']}  {how}".rstrip())
        print(f"  overall {attempt['overall']} {attempt['counts']}")
        for s in attempt["safety"]:
            print(f"  AUDIO SAFETY: {s}")
    if args.summary:
        with args.summary.open("a", encoding="utf-8", newline="\n") as md:
            md.write(summary_row(report) + "\n")
    if any(a["safety"] for a in report["attempts"]):
        return 3
    return {"PASS": 0, "FAIL": 1}.get(report["overall"], 2)


if __name__ == "__main__":
    sys.exit(main())
