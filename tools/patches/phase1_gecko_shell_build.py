"""Patch: Phase 1 slice 1 build wiring — GeckoView in :app.

Owner decision 2026-10-12: GeckoView engine. This wires it into the app:

- app/build.gradle.kts: compileSdk 37.2 (GeckoView 158 AAR metadata), arm64-v8a
  only (the GeckoView artifact in the catalog is arm64; test phone Pixel 9a),
  GeckoView dependency.
- AndroidManifest.xml: INTERNET permission (the app now browses) and the
  VoidHorizonApp Application class that owns the single GeckoRuntime.

Preflights every target before writing; already-applied is a no-op; mixed or
unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\phase1_gecko_shell_build.py
"""
import os
import sys
import tempfile
from pathlib import Path

PATCHES = [
    (
        Path("app") / "build.gradle.kts",
        [
            (
                "    namespace = \"com.voidhorizon.browser\"\n"
                "    compileSdk = 37\n",
                "    namespace = \"com.voidhorizon.browser\"\n"
                "    // GeckoView 158 AAR metadata requires compileSdk 37.2.\n"
                "    compileSdk {\n"
                "        version = release(37) {\n"
                "            minorApiLevel = 2\n"
                "        }\n"
                "    }\n",
            ),
            (
                "        testInstrumentationRunner = \"androidx.test.runner.AndroidJUnitRunner\"\n"
                "    }\n",
                "        testInstrumentationRunner = \"androidx.test.runner.AndroidJUnitRunner\"\n"
                "\n"
                "        ndk {\n"
                "            // The pinned GeckoView artifact is arm64-v8a only (test phone: Pixel 9a).\n"
                "            abiFilters += \"arm64-v8a\"\n"
                "        }\n"
                "    }\n",
            ),
            (
                "    implementation(libs.androidx.compose.material3)\n",
                "    implementation(libs.androidx.compose.material3)\n"
                "    implementation(libs.geckoview.arm64)\n",
            ),
        ],
    ),
    (
        Path("app") / "src" / "main" / "AndroidManifest.xml",
        [
            (
                "    <!--\n"
                "        Phase 0 scaffold: no permissions. INTERNET arrives with the engine spike.\n",
                "    <!-- Browsing (GeckoView). No other permissions. -->\n"
                "    <uses-permission android:name=\"android.permission.INTERNET\" />\n"
                "\n"
                "    <!--\n",
            ),
            (
                "    <application\n"
                "        android:allowBackup=\"false\"\n",
                "    <application\n"
                "        android:name=\".VoidHorizonApp\"\n"
                "        android:allowBackup=\"false\"\n",
            ),
        ],
    ),
]


def plan(path, hunks):
    text = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    states = []
    for old, new in hunks:
        old_n, new_n = old.replace("\n", nl), new.replace("\n", nl)
        done = text.count(new_n)
        if done == 1:
            states.append("applied")
            continue
        if done > 1:
            raise SystemExit(f"ABORT: {path}: replacement found {done} times: {new.strip()[:60]!r}")
        count = text.count(old_n)
        if count != 1:
            raise SystemExit(f"ABORT: {path}: anchor matched {count} times, expected 1: {old.strip()[:60]!r}")
        states.append("pending")
    if all(s == "applied" for s in states):
        return None
    if any(s == "applied" for s in states):
        raise SystemExit(f"ABORT: {path}: partially applied ({states}); refusing mixed state")
    for old, new in hunks:
        text = text.replace(old.replace("\n", nl), new.replace("\n", nl), 1)
    return text


def write_atomic(path, text):
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def main():
    staged = []
    for path, hunks in PATCHES:
        if not path.is_file():
            print(f"ABORT: missing {path}")
            return 1
        try:
            staged.append((path, plan(path, hunks), len(hunks)))
        except SystemExit as exc:
            print(exc)
            return 1
    changed = 0
    for path, new_text, n in staged:
        if new_text is None:
            print(f"already applied: {path}")
            continue
        try:
            write_atomic(path, new_text)
        except OSError as exc:
            print(f"WRITE FAILED: {path}: {exc}")
            return 1
        changed += 1
        print(f"patched {path}: {n} hunk(s)")
    print(f"{changed} file(s) changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
