"""Read-only BUG-105 watcher for an owner-driven live test of the debug app.

Sends no input, starts nothing and never sleeps, wakes or unlocks the phone. Samples only
this package's process state and media session state, and streams only VHMedia and VHT log
lines, so no titles, URLs or other apps' details are kept. Streaming matters: the phone's
log buffer overflows within minutes. Prints one line per change.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "device"))
from phone import PhoneError, select  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ADB = Path(os.environ["LOCALAPPDATA"]) / r"Android\Sdk\platform-tools\adb.exe"
PACKAGE = "com.voidhorizon.browser.debug"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--minutes", type=float, default=10)
    args = parser.parse_args()
    out = args.output.resolve()
    if not out.is_relative_to(ROOT / "logs") or out.exists():
        raise SystemExit("REFUSED: use a new output folder under logs")
    try:
        serial = select(PACKAGE, adb=ADB)
    except PhoneError as error:
        raise SystemExit(f"REFUSED: {error}")
    out.mkdir(parents=True)

    def shell(*cmd):
        return subprocess.run([str(ADB), "-s", serial, "shell", *cmd], capture_output=True, text=True, errors="replace").stdout

    since = shell("date", "+%m-%d %H:%M:%S.000").strip()
    last = None
    stream = subprocess.Popen([str(ADB), "-s", serial, "logcat", "-T", since, "-v", "time"],
                              stdout=subprocess.PIPE, text=True, errors="replace")

    def keep_lines():
        with (out / "vhmedia.txt").open("w", encoding="utf-8") as kept:
            for line in stream.stdout:
                if "VHT " in line or "VHMedia" in line:
                    kept.write(line)
                    kept.flush()

    threading.Thread(target=keep_lines, daemon=True).start()
    deadline = time.monotonic() + args.minutes * 60
    with (out / "samples.jsonl").open("w", encoding="utf-8") as log:
        while time.monotonic() < deadline:
            frozen = []
            adj = {}
            for block in shell("dumpsys", "activity", "processes", PACKAGE).split("*APP* UID")[1:]:
                name = re.search(r"ProcessRecord\{\w+ \d+:([^/ ]+)/", block)
                short = name.group(1).replace(PACKAGE, "app").replace("_disable_art_image_", "") if name else ""
                level = re.search(r"\bcur=(-?\d+)", block)
                if name and level:
                    adj[short] = int(level.group(1))
                if name and "isFrozen=true" in block:
                    frozen.append(short)
            main_adj = re.search(r"ProcessRecord\{\w+ \d+:" + re.escape(PACKAGE) + r"/.*?\bcur=(-?\d+)",
                                 shell("dumpsys", "activity", "processes", PACKAGE), re.S)
            sessions = shell("dumpsys", "media_session")
            ours = sessions.split(PACKAGE + "/VoidHorizonMedia", 1)
            state = re.search(r"state=PlaybackState \{state=(\w+)", ours[1]) if len(ours) > 1 else None
            window = shell("dumpsys", "window")
            row = {
                "app_adj": int(main_adj.group(1)) if main_adj else None,
                "adj": adj,
                "frozen": sorted(frozen),
                "service": "MediaPlaybackService" in shell("dumpsys", "activity", "services", PACKAGE),
                "state": state.group(1) if state else None,
                "locked": "isKeyguardShowing=true" in window,
                "focused": f" {PACKAGE}/" in next((l for l in window.splitlines() if "mCurrentFocus=" in l), ""),
            }
            if row != last:
                print(datetime.datetime.now().strftime("%H:%M:%S"), json.dumps(row), flush=True)
                last = row
            log.write(json.dumps({"t": round(time.time(), 1), **row}) + "\n")
            log.flush()
            time.sleep(2)
    stream.terminate()


if __name__ == "__main__":
    main()
