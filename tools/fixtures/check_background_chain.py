"""Host-driven BUG-105 fixture: no instrumentation keeps the app process important.

Uses the debug app only; saves/restores session and history while force-stopped,
and checks all four protected files. Logs/screenshots remain under logs/.
After inspecting ready.png, create continue.txt in the output folder to tap Play.
"""
import argparse
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "device"))
from phone import PhoneError, select  # noqa: E402
from shield_fixture_server import serve

ROOT = Path(__file__).resolve().parents[2]
ADB = Path(os.environ["LOCALAPPDATA"]) / r"Android\Sdk\platform-tools\adb.exe"
PACKAGE = "com.voidhorizon.browser.debug"
FILES = ("session.json", "history.json", "bookmarks.json", "downloads.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--idle-guard", action="store_true", help="Accelerate the independent site idle guard")
    parser.add_argument("--long", action="store_true", help="Play about 78 s hidden, past the previous-app window; 30-tick countdown; require the service and no freeze")
    parser.add_argument("--heavy", action="store_true", help="With --long: page burns CPU on timers between tracks; require ticks near 1 s apart")
    parser.add_argument("--screen-off", action="store_true", help="Explicitly sleep/wake the phone; owner must unlock afterward")
    parser.add_argument("--expect-stall", action="store_true", help="Negative control: require the hidden next track to stall")
    args = parser.parse_args()
    args.long = args.long or args.heavy
    run = "long105heavy" if args.heavy else "long105host" if args.long else "idle105host" if args.idle_guard else "host105"
    out = args.output.resolve()
    if not out.is_relative_to(ROOT / "logs") or out.exists():
        raise SystemExit("REFUSED: use a new output folder under logs")
    out.mkdir(parents=True)
    try:
        serial = select(PACKAGE, adb=ADB)
    except PhoneError as error:
        raise SystemExit(f"REFUSED: {error}")

    def adb(*cmd, binary=False):
        return subprocess.check_output([str(ADB), "-s", serial, *cmd], text=not binary)

    def shell(*cmd):
        return adb("shell", *cmd)

    if "USB powered: true" not in shell("dumpsys", "battery"):
        raise SystemExit("REFUSED: USB required")
    window = shell("dumpsys", "window")
    if "isKeyguardShowing=true" in window or "mDreamingLockscreen=true" in window:
        raise SystemExit("BLOCKED: owner must unlock the phone")
    # Inspect playback state only; never print other apps' titles or notifications.
    if re.search(r"state=PlaybackState \{state=(?:PLAYING|3)\b", shell("dumpsys", "media_session")):
        raise SystemExit("REFUSED: media is already playing")
    for port in (8711, 8712):
        with socket.socket() as probe:
            if probe.connect_ex(("127.0.0.1", port)) == 0:
                raise SystemExit("REFUSED: fixture port busy")
        if f"tcp:{port} " in adb("reverse", "--list"):
            raise SystemExit("REFUSED: existing reverse mapping")

    def hashes():
        return {name: shell("run-as", PACKAGE, "sha256sum", "files/profile/" + name).split()[0] for name in FILES}

    request_log = out / "requests.jsonl"
    sampling = threading.Event()

    def sample_freezer():
        # Package-limited process state only: oom adj and frozen flag per process.
        with (out / "freezer.jsonl").open("w", encoding="utf-8") as log:
            while not sampling.wait(2):
                text = shell("dumpsys", "activity", "processes", PACKAGE)
                procs = {}
                for block in text.split("*APP* UID")[1:]:
                    name = re.search(r"ProcessRecord\{\w+ \d+:([^/ ]+)/", block)
                    adj = re.search(r"\bcur=(-?\d+)", block)
                    frozen = re.search(r"isFrozen=(\w+)", block)
                    if name:
                        short = name.group(1).replace(PACKAGE, "app").replace("_disable_art_image_", "")
                        procs[short] = [int(adj.group(1)) if adj else None, frozen.group(1) == "true" if frozen else None]
                service = "MediaPlaybackService" in shell("dumpsys", "activity", "services", PACKAGE)
                log.write(json.dumps({"t": round(time.time(), 1), "media_service": service, "procs": procs}) + "\n")
                log.flush()

    backups = {}
    mapped = []
    before = None
    slept = False
    report = {}
    try:
        shell("am", "force-stop", PACKAGE)
        before = hashes()
        for name in ("session.json", "history.json"):
            backup = "cache/bug105-" + name
            if subprocess.run([str(ADB), "-s", serial, "shell", "run-as", PACKAGE, "test", "-e", backup],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
                raise SystemExit("REFUSED: existing recovery backup")
            shell("run-as", PACKAGE, "cp", "files/profile/" + name, backup)
            if shell("run-as", PACKAGE, "sha256sum", backup).split()[0] != before[name]:
                raise SystemExit("REFUSED: backup hash mismatch")
            backups[name] = backup
        # Existing session set aside only after both recovery copies are verified.
        shell("run-as", PACKAGE, "rm", "files/profile/session.json")
        for port in (8711, 8712):
            threading.Thread(target=serve, args=(port, request_log), daemon=True).start()
            adb("reverse", f"tcp:{port}", f"tcp:{port}")
            mapped.append(port)
        shell("am", "start", "-n", PACKAGE + "/com.voidhorizon.browser.MainActivity", "-a", "android.intent.action.VIEW",
              "-d", "http://localhost:8711/youtube-chain.html?run=" + run)
        time.sleep(5)
        shell("screencap", "-p", "/data/local/tmp/vh_chain105.png")
        adb("pull", "/data/local/tmp/vh_chain105.png", str(out / "ready.png"))
        shell("rm", "/data/local/tmp/vh_chain105.png")
        print("READY: inspect ready.png, then create continue.txt", flush=True)
        deadline = time.monotonic() + 90
        while not (out / "continue.txt").exists():
            if time.monotonic() > deadline:
                raise SystemExit("No reviewed fixture touch; stopped")
            time.sleep(.2)
        focus = next((line for line in shell("dumpsys", "window").splitlines() if "mCurrentFocus=" in line), "")
        if f" {PACKAGE}/" not in focus:
            raise SystemExit("REFUSED: debug app no longer focused")
        shell("input", "tap", "540", "650")
        time.sleep(2)
        shell("input", "keyevent", "3")
        if args.long:
            threading.Thread(target=sample_freezer, daemon=True).start()
        if args.screen_off:
            shell("input", "keyevent", "223")
            slept = True
        time.sleep(150 if args.long else 30)
        rows = [json.loads(line) for line in request_log.read_text().splitlines()]
        events = [row["path"].split("&ev=", 1)[1] for row in rows if f"/ok/chain-report?run={run}&ev=" in row["path"]]
        report["hidden_events"] = events
        report["hidden_next"] = "playing2" in events
        # Package-limited service evidence; process details stay local, never in shared docs.
        (out / "services.txt").write_text(shell("dumpsys", "activity", "services", PACKAGE), encoding="utf-8")
        if slept:
            shell("input", "keyevent", "224")
            slept = False
        returned = time.time()
        shell("am", "start", "-n", PACKAGE + "/com.voidhorizon.browser.MainActivity")
        time.sleep(55 if args.long else 13)
        sampling.set()
        rows = [json.loads(line) for line in request_log.read_text().splitlines()]
        report["after_return_events"] = [row["path"].split("&ev=", 1)[1] for row in rows if f"/ok/chain-report?run={run}&ev=" in row["path"]]
        if args.long:
            ended = next((row["t"] for row in rows if row["path"].endswith("&ev=ended1")), None)
            samples = [json.loads(line) for line in (out / "freezer.jsonl").read_text().splitlines()]
            hidden = [s for s in samples if ended is not None and ended + 3 <= s["t"] <= returned]
            report["hidden_samples"] = len(hidden)
            report["service_always"] = all(s["media_service"] for s in hidden)
            report["app_adj_max"] = max((s["procs"]["app"][0] for s in hidden if "app" in s["procs"]), default=None)
            report["frozen_samples"] = sum(any(p[1] for p in s["procs"].values()) for s in hidden)
            report["long_ok"] = (bool(hidden) and report["service_always"] and not report["frozen_samples"]
                                 and report["app_adj_max"] is not None and report["app_adj_max"] <= 250)
        if args.heavy:
            events = [(row["t"], row["path"].rsplit("&ev=", 1)[1]) for row in rows if "/ok/chain-report" in row["path"] and "&ev=" in row["path"]]
            done = next((t for t, event in events if event == "playing2"), None)
            ticks = [t for t, event in events if event.startswith("tick") and ended is not None and t >= ended and (done is None or t <= done)]
            report["ticks"] = len(ticks)
            report["tick_gap_max"] = round(max((b - a for a, b in zip(ticks, ticks[1:])), default=0), 1)
            report["next_after_end"] = round(done - ended, 1) if done and ended else None
            report["long_ok"] = report["long_ok"] and bool(done) and report["tick_gap_max"] <= 3
        print(json.dumps(report), flush=True)
    finally:
        if slept:
            shell("input", "keyevent", "224")
        shell("am", "force-stop", PACKAGE)
        for name, backup in backups.items():
            if shell("run-as", PACKAGE, "sha256sum", backup).split()[0] != before[name]:
                raise SystemExit("RECOVERY BLOCKED: backup changed; retained")
            staged = "files/profile/bug105-restore-" + name
            shell("run-as", PACKAGE, "cp", backup, staged)
            if shell("run-as", PACKAGE, "sha256sum", staged).split()[0] != before[name]:
                raise SystemExit("RECOVERY BLOCKED: staged restore changed; backup retained")
            shell("run-as", PACKAGE, "mv", staged, "files/profile/" + name)
            shell("run-as", PACKAGE, "rm", backup)
        for port in mapped:
            adb("reverse", "--remove", f"tcp:{port}")
        if before is not None:
            after = hashes()
            report["profile_unchanged"] = before == after
            (out / "profile-hashes.json").write_text(json.dumps({"before": before, "after": after}))
        (out / "result.json").write_text(json.dumps(report, indent=2))
        print("Profile unchanged:", report.get("profile_unchanged"), flush=True)
    if report.get("profile_unchanged") is not True or report.get("hidden_next") == args.expect_stall or report.get("long_ok") is False:
        raise SystemExit("FAIL: unexpected chain result or changed protected profile")


if __name__ == "__main__":
    main()
