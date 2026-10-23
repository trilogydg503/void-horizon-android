"""Release-candidate phone acceptance harness, with a dry mode against the installed debug app.

dry      com.voidhorizon.browser.debug. Never launches, navigates, inputs or writes app data:
         device/package/certificate checks, the installed APK's Shield engine vs. the release
         fixture expectations, fixture servers + adb reverse + a phone-shell probe (no app),
         an idle UID-socket sample only when the app is not running, and read-only
         before/after hashes of the four saved-profile files.
release  com.voidhorizon.browser only, after the owner approved signing and a candidate was
         built. Requires a candidate_preflight.py PREFLIGHT_PASS report whose APK SHA-256 and
         certificate match the installed package, plus --release-profile-is-test-profile.
         Launches/navigates the release app (fills its profile with fixture visits).

Never installs, uninstalls, clears data, changes settings or signs. Output stays in a new
folder under ignored logs. Agent-observed results only; owner sensory checks stay open.
"""
import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEBUG, RELEASE = "com.voidhorizon.browser.debug", "com.voidhorizon.browser"
ACTIVITY = "com.voidhorizon.browser.MainActivity"
PORTS = (8721, 8722)
RESERVED = 8719  # LoadErrorTest/HistoryTest need it refused
PROFILE = ("session.json", "bookmarks.json", "downloads.json", "history.json")
FIXTURE_LOG = ROOT / "logs/release-fixtures/requests.jsonl"
OWNER_CHECKS = [
    "Audible playback, background/screen-off continuity and Stop (Audio is King)",
    "Private-tab media really silent after closing the private tab",
    "Lock-screen media controls and fullscreen video",
    "Real-site rendering and cosmetic hiding (loopback disables generic cosmetics: EasyList @@...$generichide)",
    "TalkBack traversal/speech and system large text",
    "Launcher/themed icon of the release package",
]


class Failure(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Failure(message)


def default_adb():
    found = shutil.which("adb")
    return Path(found) if found else Path(os.environ.get("LOCALAPPDATA", "")) / "Android/Sdk/platform-tools/adb.exe"


class Device:
    """Every command targets one explicit serial; a nonzero exit is a failure, never success."""

    def __init__(self, adb, serial, run=subprocess.run):
        self.adb_path, self.serial, self.run = adb, serial, run

    def adb(self, *args, timeout=120, check=True):
        result = self.run([str(self.adb_path), "-s", self.serial, *args], stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=timeout, check=False)
        require(result.returncode == 0 or not check, f"ADB operation failed: {args[0]} (exit {result.returncode})")
        return result.stdout.decode("utf-8", errors="replace")

    def shell(self, command, timeout=120, check=True):
        return self.adb("shell", command, timeout=timeout, check=check)


def select_serial(adb, run=subprocess.run, environ=os.environ):
    result = run([str(adb), "devices", "-l"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, check=False)
    require(result.returncode == 0, "adb devices failed")
    rows = [line.split() for line in result.stdout.decode("utf-8", errors="replace").splitlines()[1:] if line.strip()]
    ready = [r[0] for r in rows if len(r) > 1 and r[1] == "device"]
    wanted = environ.get("ANDROID_SERIAL")
    if wanted:
        require(wanted in ready, "ANDROID_SERIAL is not an authorized, online device")
        return wanted
    require(len(ready) == 1, f"Exactly one authorized device required ({len(ready)} ready); set ANDROID_SERIAL")
    return ready[0]


def device_state(device):
    battery = device.shell("dumpsys battery")
    level = re.search(r"level: (\d+)", battery)
    return {"model": device.shell("getprop ro.product.model").strip(),
            "android": device.shell("getprop ro.build.version.release").strip(),
            "sdk": device.shell("getprop ro.build.version.sdk").strip(),
            "usb_powered": "USB powered: true" in battery, "battery": int(level[1]) if level else None,
            "locked": "isKeyguardShowing=true" in device.shell("dumpsys window")}


def package_info(device, package):
    uid = re.search(rf"package:{re.escape(package)} uid:(\d+)", device.shell(f"pm list packages -U {package}"))
    require(uid is not None, f"{package} is not installed")
    dump = device.shell(f"dumpsys package {package}")
    field = lambda name: (re.search(rf"{name}=(\S+)", dump) or [None, None])[1]
    paths = [line[len("package:"):].strip() for line in device.shell(f"pm path {package}").splitlines() if line.startswith("package:")]
    require(len(paths) == 1 and paths[0].endswith("/base.apk"), "Unexpected installed APK layout (split APKs need review)")
    return {"package": package, "uid": uid[1], "version_name": field("versionName"), "version_code": field("versionCode"),
            "debuggable": bool(re.search(r"pkgFlags=\[[^\]]*\bDEBUGGABLE\b", dump)),
            "first_install": field("firstInstallTime"), "last_update": field("lastUpdateTime"), "apk_path": paths[0]}


def media_playing(device, package):
    inside = False
    for line in device.shell("dumpsys media_session").splitlines():
        if re.match(r"^\s{4}\S.*\(userId=", line):
            inside = f" {package}/" in line
        elif re.match(r"^\s{0,3}\S", line):
            inside = False
        if inside and re.search(r"state=PlaybackState \{state=(PLAYING|3)\b", line):
            return True
    return False


def app_pids(device, package):
    rows = device.shell(f"ps -A -o PID,NAME | grep -F {package}", check=False).splitlines()
    own = re.compile(rf"^{re.escape(package)}(:.*)?$")
    return [p[0] for p in (r.split() for r in rows) if len(p) >= 2 and p[0].isdigit() and own.match(p[1])]


def profile_hashes(device, package):
    """Read-only hashes (debug run-as only). An absent file is recorded, never assumed."""
    require(package == DEBUG, "Profile hashing uses run-as and is debug-only")
    result = {}
    for name in PROFILE:
        out = device.shell(f"run-as {package} sha256sum files/profile/{name}", check=False)
        match = re.match(r"([0-9a-f]{64})\s", out)
        result[name] = match[1] if match else ("absent" if "No such file" in out else None)
        require(result[name] is not None, f"Cannot hash {name}")
    return result


def certificates(apksigner_output):
    text = "\n".join(apksigner_output.splitlines())
    require(re.search(r"^Verifies$", text, re.M), "APK signature verification did not succeed")
    digests = re.findall(r"^Signer #\d+ certificate SHA-256 digest: ([0-9a-fA-F]{64})$", text, re.M)
    names = re.findall(r"^Signer #\d+ certificate DN: (.*)$", text, re.M)
    require(len(digests) == 1, "Exactly one signer expected")
    return {"sha256": digests[0].lower(), "dn": names[0] if names else None,
            "android_debug": bool(names and re.search(r"CN=Android Debug(?:,|$)", names[0]))}


def preflight_binding(report_path, apk_sha256, signer):
    report = json.loads(Path(report_path).read_text(encoding="utf-8"))
    require(report.get("status") == "PREFLIGHT_PASS_DEVICE_NOT_RUN" and report.get("package") == RELEASE,
            "Preflight report is not a release PREFLIGHT_PASS")
    require(report.get("apk_sha256") == apk_sha256, "Installed release APK differs from the preflighted candidate")
    require(report.get("certificate_sha256") == signer["sha256"] and not signer["android_debug"],
            "Installed release signer differs from the preflighted certificate")
    return {"project_commit": report.get("project_commit"), "apk_sha256": apk_sha256, "certificate_sha256": signer["sha256"]}


def audit_fixture(rows, run, manifest):
    """Server-side evidence for one run: one document, every allowed control, zero blocked arrivals."""
    mine = [r for r in rows if r.get("run") == run]
    documents = [r for r in mine if r["path"] == "/release.html"]
    done = [r for r in mine if r["path"] == "/ok/done"]
    controls = []
    for control in manifest["controls"]:
        hits = [r for r in mine if r.get("control") == control["name"] and r["path"] == control["path"] and r["port"] == control["port"]]
        ok = bool(hits) if control["expect"] == "allowed" else not hits
        controls.append({"name": control["name"], "expect": control["expect"], "arrivals": len(hits), "ok": ok})
    unknown = [r["path"] for r in mine if r["path"] not in {"/release.html", "/ok/done"} and not r.get("control")]
    passed = len(documents) == 1 and len(done) == 1 and all(c["ok"] for c in controls) and not unknown
    return {"run": run, "documents": len(documents), "done": len(done), "controls": controls,
            "unattributed_paths": unknown, "pass": passed}


def read_log(since):
    if not FIXTURE_LOG.is_file():
        return []
    return [row for row in (json.loads(line) for line in FIXTURE_LOG.read_text(encoding="utf-8").splitlines() if line.strip())
            if row.get("t", 0) >= since]


def fully_drawn_ms(logcat, package):
    components = [f"{package}/{ACTIVITY}"]
    if ACTIVITY.startswith(package + "."):
        components.append(package + "/" + ACTIVITY[len(package):])
    lines = [l for l in logcat.splitlines() if any(f"Fully drawn {c}:" in l for c in components)]
    match = re.search(r":\s*\+(?:(\d+)s)?(\d+)ms", lines[-1]) if lines else None
    return (int(match[1] or 0) * 1000 + int(match[2])) if match else None


def listening(port):
    import socket
    with socket.socket() as probe:
        probe.settimeout(0.5)
        return probe.connect_ex(("127.0.0.1", port)) == 0


class Session:
    """Owns fixture processes and reverse mappings; cleanup touches only what it created."""

    def __init__(self, device, out):
        self.device, self.out, self.mapped, self.server = device, out, [], None

    def start_fixtures(self):
        require(not any(listening(p) for p in (*PORTS, RESERVED)), "Fixture ports 8721/8722 (or reserved 8719) already in use")
        existing = self.device.adb("reverse", "--list")
        require(not any(re.search(rf"tcp:{p}\b", existing) for p in (*PORTS, RESERVED)), "Existing reverse mapping; preserving it")
        self.log = (self.out / "fixture-server.txt").open("wb")
        self.server = subprocess.Popen([sys.executable, str(ROOT / "tools/release/release_fixture_server.py")],
                                       cwd=ROOT, stdout=self.log, stderr=subprocess.STDOUT)
        deadline = time.monotonic() + 10
        while not all(listening(p) for p in PORTS):
            require(self.server.poll() is None and time.monotonic() < deadline, "Release fixture server did not start")
            time.sleep(0.2)
        for port in PORTS:
            self.device.adb("reverse", f"tcp:{port}", f"tcp:{port}")
            self.mapped.append(port)
        require(not re.search(rf"tcp:{RESERVED}\b", self.device.adb("reverse", "--list")), "Reserved 8719 is mapped")

    def close(self):
        for port in self.mapped:
            self.device.adb("reverse", "--remove", f"tcp:{port}", check=False)
        self.mapped = []
        if self.server and self.server.poll() is None:
            self.server.terminate()
            self.server.wait(timeout=10)
        if getattr(self, "log", None):
            self.log.close()


def phone_probe(device, run):
    request = f"GET /ok/probe?run={run} HTTP/1.0\\r\\nHost: localhost\\r\\n\\r\\n"
    # toybox nc exits at stdin EOF before the reply arrives; keep stdin open briefly.
    out = device.shell(f"(printf '{request}'; sleep 2) | nc -w 5 127.0.0.1 {PORTS[0]}", check=False)
    return out.startswith("HTTP/1.0 200") or out.startswith("HTTP/1.1 200")


def uid_sockets(package, seconds, launch, serial):
    args = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "tools/spike/Watch-UidSockets.ps1"),
            "-Package", package, "-Seconds", str(seconds)] + (["-Launch"] if launch else [])
    # The sampler targets only the device in ANDROID_SERIAL; pass the selected one explicitly.
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=seconds + 180, check=False,
                            env={**os.environ, "ANDROID_SERIAL": serial})
    text = result.stdout.decode("utf-8", errors="replace")
    summary = re.search(r"summary: (\d+) remote endpoint\(s\), (\d+) unapproved", text)
    # Watch-UidSockets.ps1 exits 3 exactly when it lists UNAPPROVED endpoints: that is a finding
    # to report (the caller fails the run), not a sampler failure that would discard the evidence.
    require(summary is not None and (result.returncode, int(summary[2]) > 0) in ((0, False), (3, True)),
            "UID socket sampler failed or produced no summary")
    return {"endpoints": int(summary[1]), "unapproved": int(summary[2]), "exit": result.returncode,
            "lines": [l for l in text.splitlines() if l.startswith(("approved", "UNAPPROVED", "system-dns"))]}


def engine_check(apk, out, node="node"):
    manifest_path = out / "release-manifest.json"
    manifest = json.loads(subprocess.run([sys.executable, str(ROOT / "tools/release/release_fixture_server.py"), "--print-manifest"],
                                         stdout=subprocess.PIPE, check=True, timeout=60).stdout)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    with zipfile.ZipFile(apk) as archive:
        engine = archive.read("assets/shield/engine.bin")
    engine_path = out / "candidate-engine.bin"
    engine_path.write_bytes(engine)
    result = subprocess.run([node, str(ROOT / "tools/release/release_shield_controls.mjs"), str(engine_path), str(manifest_path)],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180, check=False)
    require(result.returncode in (0, 1), "Shield control check could not run")
    check = json.loads(result.stdout)
    check.update({"engine_sha256": hashlib.sha256(engine).hexdigest(), "pass": result.returncode == 0})
    return manifest, check


def release_flow(device, package, out, manifest, cold_runs):
    """Launch, readiness, VIEW navigation, server audit and cold-start/PSS samples (release only)."""
    require(package == RELEASE, "Release flow is release-package only")
    results = {"cold_starts": []}
    for index in range(cold_runs):
        device.shell(f"am force-stop {package}")
        time.sleep(3)
        since = device.shell("date +'%m-%d %H:%M:%S.000'").strip()
        start = device.shell(f"am start -W -n {package}/{ACTIVITY}")
        total = re.search(r"TotalTime:\s+(\d+)", start)
        drawn = None
        for _ in range(60):
            drawn = fully_drawn_ms(device.adb("logcat", "-d", "-T", since, "-s", "ActivityTaskManager:I"), package)
            if drawn is not None:
                break
            time.sleep(0.5)
        results["cold_starts"].append({"first_frame_ms": int(total[1]) if total else None, "ready_ms": drawn})
    run = "rel" + secrets.token_hex(6)
    since = time.time()
    device.shell(f"am start -a android.intent.action.VIEW -c android.intent.category.BROWSABLE "
                 f"-d 'http://localhost:{PORTS[0]}/release.html?run={run}' {package}")
    deadline = time.monotonic() + 60
    while not any(r["path"] == "/ok/done" for r in read_log(since) if r.get("run") == run):
        require(time.monotonic() < deadline, "Release fixture page did not report completion")
        time.sleep(1)
    time.sleep(3)  # late arrivals would still be counted
    results["fixture_audit"] = audit_fixture(read_log(since), run, manifest)
    time.sleep(10)
    pss = []
    for pid in app_pids(device, package):
        match = re.search(r"TOTAL PSS:\s+(\d+)", device.shell(f"dumpsys meminfo {pid}"))
        if match:
            pss.append(int(match[1]))
    results["pss_kb"] = {"processes": len(pss), "total": sum(pss)}
    validate_measurements(results)
    return results


def validate_measurements(results):
    require(bool(results["cold_starts"]) and all(
        isinstance(row.get("first_frame_ms"), int) and row["first_frame_ms"] > 0 and
        isinstance(row.get("ready_ms"), int) and row["ready_ms"] > 0
        for row in results["cold_starts"]), "Missing startup/readiness measurement")
    require(results["pss_kb"]["processes"] > 0 and results["pss_kb"]["total"] > 0,
            "Missing process memory measurement")


def run(args, runner=subprocess.run):
    logs = (ROOT / "logs").resolve()
    out = Path(args.output).resolve()
    require(out.is_relative_to(logs) and out != logs and not out.exists(), "Output must be a new folder under logs")
    package = DEBUG if args.mode == "dry" else RELEASE
    if args.mode == "release":
        require(args.preflight and args.release_profile_is_test_profile,
                "Release mode needs --preflight <PREFLIGHT_PASS report> and --release-profile-is-test-profile")
    adb = Path(args.adb)
    device = Device(adb, select_serial(adb, runner), runner)
    out.mkdir(parents=True)
    report = {"schema": 1, "mode": args.mode, "package": package, "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
              "device": device_state(device), "status": "FAIL", "owner_checks_not_run": OWNER_CHECKS}
    session = Session(device, out)
    try:
        require(report["device"]["usb_powered"], "Selected phone must be USB powered")
        info = package_info(device, package)
        report["package_info"] = {k: v for k, v in info.items() if k != "apk_path"}
        require(info["debuggable"] == (args.mode == "dry"), "Package debuggability does not match the mode")
        require(not media_playing(device, package), f"{package} is playing media; stop it first (Audio is King)")
        apk = out / "installed.apk"
        device.adb("pull", info["apk_path"], str(apk), timeout=600)
        apk_sha256 = hashlib.sha256(apk.read_bytes()).hexdigest()
        signed = runner([str(args.java), "-jar", str(Path(args.sdk_tools) / "lib/apksigner.jar"), "verify", "--verbose", "--print-certs", str(apk)],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180, check=False)
        require(signed.returncode == 0, "apksigner failed")
        signer = certificates(signed.stdout.decode("utf-8", errors="replace"))
        report["apk"] = {"sha256": apk_sha256, "bytes": apk.stat().st_size, "signer": signer}
        if args.mode == "release":
            report["candidate"] = preflight_binding(args.preflight, apk_sha256, signer)
        else:
            report["release_mode_would_refuse"] = [m for m, bad in (("debuggable package", info["debuggable"]),
                                                                    ("Android Debug certificate", signer["android_debug"]),
                                                                    ("debug application ID", True)) if bad]
            report["profile_before"] = profile_hashes(device, package)
        manifest, report["shield_controls"] = engine_check(apk, out, args.node)
        require(report["shield_controls"]["pass"], "Installed engine disagrees with release fixture expectations")
        apk.unlink()  # the APK is reproducible from the phone; keep evidence small
        session.start_fixtures()
        probe_run = "probe" + secrets.token_hex(4)
        since = time.time() - 1
        report["phone_path_probe"] = phone_probe(device, probe_run) and any(r.get("run") == probe_run for r in read_log(since))
        require(report["phone_path_probe"], "Phone could not reach the release fixture through adb reverse")
        if args.mode == "dry":
            running = bool(app_pids(device, package))
            report["idle_uid_sockets"] = None if running else uid_sockets(package, args.socket_seconds, False, device.serial)
            report["notes"] = ["App running: idle socket sample skipped (owner browsing is not inspected)"] if running else []
            report["not_run_in_dry_mode"] = ["cold/hot start", "VIEW navigation + fixture audit", "PSS", "launch self-traffic"]
        else:
            report["release_flow"] = release_flow(device, package, out, manifest, args.cold_runs)
            report["self_traffic"] = uid_sockets(package, args.socket_seconds, True, device.serial)
            require(report["release_flow"]["fixture_audit"]["pass"], "Release fixture audit failed")
            require(report["self_traffic"]["unapproved"] == 0, "Unapproved self-traffic endpoint")
        report["status"] = "DRY_PASS" if args.mode == "dry" else "RELEASE_DEVICE_PASS_OWNER_CHECKS_OPEN"
    except Failure as error:
        report["error"] = str(error)
    finally:
        session.close()
        report["mappings_left"] = [p for p in (*PORTS, RESERVED) if re.search(rf"tcp:{p}\b", device.adb("reverse", "--list", check=False))]
        if args.mode == "dry" and "profile_before" in report:
            try:
                report["profile_after"] = profile_hashes(device, package)
            except Failure as error:
                report["profile_after"] = None
                report["error"] = f"Profile re-check failed: {error}"
            if report["profile_after"] != report["profile_before"]:
                report["status"] = "FAIL"
                report["error"] = report.get("error") or "Debug profile changed during dry run"
        if report["mappings_left"]:
            report["status"], report["error"] = "FAIL", "Reverse mappings left behind"
        (out / "acceptance.json").write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({k: report.get(k) for k in ("mode", "status", "error")}, sort_keys=True))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mode", choices=("dry", "release"), required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--preflight", help="release: candidate_preflight.py report for the installed candidate")
    parser.add_argument("--release-profile-is-test-profile", action="store_true",
                        help="release: confirm the release app's profile holds no data you want to keep")
    parser.add_argument("--adb", default=str(default_adb()))
    parser.add_argument("--sdk-tools", default=str(Path(os.environ.get("LOCALAPPDATA", "")) / "Android/Sdk/build-tools/36.0.0"))
    parser.add_argument("--java", default=r"C:\Program Files\Android\Android Studio\jbr\bin\java.exe")
    parser.add_argument("--node", default="node")
    parser.add_argument("--cold-runs", type=int, default=5)
    parser.add_argument("--socket-seconds", type=int, default=30)
    args = parser.parse_args(argv)
    try:
        report = run(args)
    except Failure as error:
        raise SystemExit(f"REFUSED: {error}")
    return 0 if report["status"] != "FAIL" else 1


if __name__ == "__main__":
    raise SystemExit(main())
