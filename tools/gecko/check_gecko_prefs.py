r"""Gecko bump routine, step 4: verify every engine pref still exists in Gecko.

Reads app/src/main/assets/gecko/engine-prefs.json, downloads each Gecko source
file named in "defined_in" at the given release ref from Mozilla's GitHub
mirror (github.com/mozilla-firefox/firefox), and checks that the pref name
still appears there. A renamed or removed pref otherwise fails silently and
could, for example, switch Safe Browsing back on.

Downloaded files are only searched as text, never executed. Read-only for the
repository.

Usage (PowerShell, from the repo root):
    python tools\gecko\check_gecko_prefs.py                  # ref derived from the pinned GeckoView
    python tools\gecko\check_gecko_prefs.py --ref FIREFOX_159_0_1_BUILD1

GeckoView's version string does not name its Firefox dot release (159.0.1 is published as
159.0.<buildid>), so without --ref the check refuses to guess once a dot-release tag exists.

Exit codes: 0 all prefs found, 1 missing pref(s) or error.
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
PREFS_FILE = REPO / "app" / "src" / "main" / "assets" / "gecko" / "engine-prefs.json"
CATALOG = REPO / "gradle" / "libs.versions.toml"
RAW = "https://raw.githubusercontent.com/mozilla-firefox/firefox/{ref}/{path}"
MAX_BYTES = 8 * 1024 * 1024
TIMEOUT = 30


def fetch(ref, path):
    url = RAW.format(ref=ref, path=path)
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as resp:
            data = resp.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as exc:
        return None, f"HTTP {exc.code}"
    except OSError as exc:
        return None, str(exc)
    if len(data) > MAX_BYTES:
        return None, "file larger than limit"
    return data.decode("utf-8", errors="replace"), None


def pinned_version():
    m = re.search(r'^geckoview\s*=\s*"([^"]+)"', CATALOG.read_text(encoding="utf-8"), re.M)
    if not m:
        raise SystemExit("ERROR: no geckoview version in gradle/libs.versions.toml")
    return m.group(1)


def dot_release_tags(major, minor):
    """First builds of this release's dot releases, desktop and Android-only. Fails closed."""
    found = []
    for dot in range(1, 6):
        for prefix in ("FIREFOX", "FIREFOX-ANDROID"):
            ref = f"{prefix}_{major}_{minor}_{dot}_BUILD1"
            text, err = fetch(ref, "modules/libpref/init/all.js")
            if text is not None:
                found.append(ref)
            elif err != "HTTP 404":
                raise SystemExit(f"ERROR: could not check {ref} ({err}); pass --ref")
    return found


def derive_ref(version):
    """158.0.20261007201254 -> newest FIREFOX_158_0_BUILDn tag that exists, unless a dot release exists."""
    major, minor = version.split(".")[:2]
    dots = dot_release_tags(major, minor)
    if dots:
        raise SystemExit(f"ERROR: {version} may be a dot release ({', '.join(dots)} exist); "
                         "map its POM revision to a tag and pass --ref")
    best = None
    for n in range(1, 10):
        ref = f"FIREFOX_{major}_{minor}_BUILD{n}"
        text, err = fetch(ref, "modules/libpref/init/all.js")
        if text is None:
            if best:
                break
            continue
        best = ref
    if not best:
        raise SystemExit(f"ERROR: no FIREFOX_{major}_{minor}_BUILDn tag found; pass --ref")
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ref", help="git ref/tag of the Gecko release to check")
    args = parser.parse_args()

    spec = json.loads(PREFS_FILE.read_text(encoding="utf-8"))
    entries = list(spec.get("prefs", [])) + list(spec.get("intentionally_not_set", []))
    version = pinned_version()
    ref = args.ref or derive_ref(version)
    print(f"GeckoView pinned: {version}")
    print(f"checking against: {ref}")

    cache = {}
    missing = 0
    for entry in entries:
        name = entry["name"]
        pattern = re.compile(r"(?<![\w.-])" + re.escape(name) + r"(?![\w.-])")
        found_in = []
        problems = []
        for path in entry.get("defined_in", []):
            if path not in cache:
                cache[path] = fetch(ref, path)
            text, err = cache[path]
            if text is None:
                problems.append(f"{path}: {err}")
            elif pattern.search(text):
                found_in.append(path)
        status = "ok  " if found_in else "MISSING"
        if not found_in:
            missing += 1
        where = ", ".join(found_in) if found_in else "; ".join(problems) or "not found in " + ", ".join(entry.get("defined_in", []))
        print(f"{status} {name:52} {where}")

    print(f"{len(entries) - missing}/{len(entries)} prefs found")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
