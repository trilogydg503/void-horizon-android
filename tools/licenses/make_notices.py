"""Generate app/src/main/assets/notices/notices.json from what the app actually ships.

Inputs (all local, no network):
  * a `releaseRuntimeClasspath` dependency report (see list_runtime_licenses.py) — Maven modules
    and the licence each POM declares;
  * tools/shield/package-lock.json — production npm packages bundled into Horizon Shield;
  * tools/shield/lists/SOURCES.json and lists/ubo/SOURCES.json — filter-list data in engine.bin.

Usage (project root):

    python tools\\licenses\\make_notices.py logs\\release-deps.txt --gecko-tag FIREFOX_158_0_BUILD2
    python tools\\licenses\\make_notices.py logs\\release-deps.txt --gecko-tag FIREFOX_158_0_BUILD2 --check

`--gecko-tag` is the Firefox source tag of the pinned GeckoView (shown as its source location): a
`FIREFOX_...` tag or the exact 40-character git revision, the forms LicencesTest accepts. For a release
tagged only `FIREFOX-ANDROID_...` (e.g. GeckoView 162.0), pass the tag's git revision (BUG-118).
`--check` writes nothing and exits 1 when the committed file is stale. Any unknown licence, a
missing licence text, or a GeckoView version different from the version catalog aborts.
"""
import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from list_runtime_licenses import licences, resolved_modules  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "app" / "src" / "main" / "assets" / "notices"
OUTPUT = ASSETS / "notices.json"

LICENCES = {
    "MPL-2.0": {"title": "Mozilla Public License 2.0", "text": "licenses/MPL-2.0.txt",
                "url": "https://www.mozilla.org/MPL/2.0/"},
    "Apache-2.0": {"title": "Apache License 2.0", "text": "licenses/Apache-2.0.txt",
                   "url": "https://www.apache.org/licenses/LICENSE-2.0"},
    "MIT": {"title": "MIT License", "text": "licenses/MIT-tldts.txt",
            "url": "https://opensource.org/license/mit"},
    "GPL-3.0": {"title": "GNU General Public License v3.0", "text": "licenses/GPL-3.0.txt",
                "url": "https://www.gnu.org/licenses/gpl-3.0.html"},
    "CC-BY-SA-3.0": {"title": "Creative Commons Attribution-ShareAlike 3.0", "text": "licenses/CC-BY-SA-3.0.txt",
                     "url": "https://creativecommons.org/licenses/by-sa/3.0/"},
    "Android-SDK": {"title": "Android Software Development Kit License (Google, proprietary)", "text": None,
                    "url": "https://developer.android.com/studio/terms"},
}
ORDER = list(LICENCES)

POM_NAMES = {
    "The Apache Software License, Version 2.0": "Apache-2.0",
    "The Apache License, Version 2.0": "Apache-2.0",
    "Apache License, Version 2.0": "Apache-2.0",
    "Apache-2.0": "Apache-2.0",
    "The Mozilla Public License, v. 2.0": "MPL-2.0",
    "Android Software Development Kit License": "Android-SDK",
}


def fail(message):
    raise SystemExit(f"ABORT: {message}")


def catalog_gecko_version():
    text = (ROOT / "gradle" / "libs.versions.toml").read_text(encoding="utf-8")
    match = re.search(r'^geckoview = "([^"]+)"', text, re.MULTILINE)
    if not match:
        fail("geckoview version not found in gradle/libs.versions.toml")
    return match.group(1)


def maven_components(report, gecko_tag):
    components = []
    for group, name, version in resolved_modules(report):
        if name.endswith("-bom"):
            continue  # version platform, no shipped code
        found, problem = licences(group, name, version)
        if problem or not found:
            fail(f"{group}:{name}:{version} declares no licence ({problem or 'none'})")
        ids = sorted({POM_NAMES.get(label) for label in found})
        if None in ids:
            fail(f"{group}:{name}:{version} has an unmapped licence {found}; add it to POM_NAMES after review")
        entry = {"name": f"{group}:{name}", "version": version, "licence": ids[0]}
        if group == "org.mozilla.geckoview":
            if version != catalog_gecko_version():
                fail(f"GeckoView {version} differs from the version catalog")
            entry["source"] = f"https://github.com/mozilla-firefox/firefox/tree/{gecko_tag}/mobile/android/geckoview"
            entry["note"] = "Browser engine, unmodified binary from maven.mozilla.org"
        elif group == "com.google.android.gms":
            entry["note"] = "Required by GeckoView for WebAuthn; talks to the phone's Google Play services app"
        components.append(entry)
    return components


def npm_components():
    lock = json.loads((ROOT / "tools" / "shield" / "package-lock.json").read_text(encoding="utf-8"))
    components = []
    for path, info in sorted(lock.get("packages", {}).items()):
        if not path.startswith("node_modules/") or info.get("dev"):
            continue
        name = path[len("node_modules/"):]
        licence = info.get("license")
        if licence not in LICENCES:
            fail(f"npm {name} has licence {licence!r}; review before shipping")
        components.append({
            "name": name, "version": info["version"], "licence": licence,
            "source": f"https://www.npmjs.com/package/{name}/v/{info['version']}",
            "note": "Bundled unmodified into Horizon Shield",
        })
    return components


def list_components():
    lists = json.loads((ROOT / "tools" / "shield" / "lists" / "SOURCES.json").read_text(encoding="utf-8-sig"))
    ubo = json.loads((ROOT / "tools" / "shield" / "lists" / "ubo" / "SOURCES.json").read_text(encoding="utf-8-sig"))
    components = []
    for item in lists["lists"]:
        if item.get("format") == "ublock":
            components.append({
                "name": item["title"], "version": item["version"], "licence": "GPL-3.0",
                "source": item["url"],
                "note": f"Filter list data in Horizon Shield, in Balanced and Strict. Attribution: "
                        f"{item['attribution']}. Newer versions are downloaded from ublockorigin.github.io "
                        f"while the app is open.",
            })
            continue
        components.append({
            "name": item["title"], "version": item["version"], "licence": "CC-BY-SA-3.0",
            "source": item["url"],
            "note": f"Filter list data in Horizon Shield, used under CC BY-SA 3.0 (dual licensed with "
                    f"GPL-3.0-or-later). Attribution: {item['attribution']}. Newer versions are downloaded "
                    f"from easylist.to while the app is open"
                    + (" and Strict protection is on." if item.get("mode") == "strict" else "."),
        })
    components.append({
        "name": "uBlock Origin scriptlets and redirect resources",
        "version": f"{ubo['release']} · {ubo['commit'][:12]}", "licence": "GPL-3.0",
        "source": ubo["source"],
        "note": f"Data in Horizon Shield (Ghostery's resources.json conversion), run as page scripts on "
                f"the sites filter rules name (YouTube only with Remove YouTube video ads). "
                f"Upstream: {ubo['upstream']}. Attribution: {ubo['attribution']}.",
    })
    components.append({
        "name": "uBlock filters (uAssets), YouTube subset",
        "version": ubo["filters"]["commit"][:12], "licence": "GPL-3.0",
        "source": ubo["filters"]["source"],
        "note": f"Filter data in Horizon Shield, YouTube rules only, updated with the app. "
                f"Attribution: {ubo['attribution']}.",
    })
    return components


def build(report, gecko_tag):
    components = maven_components(report, gecko_tag) + npm_components() + list_components()
    used = sorted({c["licence"] for c in components}, key=ORDER.index)
    for licence in used:
        text = LICENCES[licence]["text"]
        if text and not (ASSETS / text).is_file():
            fail(f"licence text {text} is missing")
    components.sort(key=lambda c: (ORDER.index(c["licence"]), c["name"].lower()))
    document = {
        "schema": 1,
        "licences": {licence: LICENCES[licence] for licence in used},
        "components": components,
    }
    return json.dumps(document, indent=2, ensure_ascii=False) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("report")
    parser.add_argument("--gecko-tag", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"FIREFOX_[A-Za-z0-9_]+|[0-9a-f]{40}", args.gecko_tag):
        fail(f"--gecko-tag {args.gecko_tag!r} is not a FIREFOX_... tag or a 40-character git revision "
             "(LicencesTest rejects it); for an Android-only tag pass its exact git revision (BUG-118)")
    text = build(Path(args.report), args.gecko_tag)
    current = OUTPUT.read_text(encoding="utf-8") if OUTPUT.is_file() else None
    count = text.count('"licence":')
    if args.check:
        print("notices.json is current" if current == text else "notices.json is STALE; regenerate it")
        return 0 if current == text else 1
    if current == text:
        print(f"Already current ({count} components); no write")
        return 0
    fd, temp = tempfile.mkstemp(dir=ASSETS, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as output:
            output.write(text)
        os.replace(temp, OUTPUT)
    finally:
        if os.path.exists(temp):
            os.remove(temp)
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({count} components)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
