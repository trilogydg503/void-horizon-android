r"""Proves the YouTube canary probe is absent from a build (release) or present (canary control).

Scans an APK without installing it: entry names (assets/canary-probe/), every classes*.dex,
the binary AndroidManifest.xml and resources.arsc, for the canary's markers in UTF-8 and
UTF-16LE. Run it on the release APK (must be clean) and on the canary APK with
--expect-present (must find every marker), so a clean result cannot come from a scanner that
finds nothing.

  python tools\canary\check_release_clean.py app\build\outputs\apk\release\app-release-unsigned.apk
  python tools\canary\check_release_clean.py app\build\outputs\apk\canary\app-canary.apk --expect-present
Exit codes: 0 as expected, 1 not as expected, 2 input error.
"""
import argparse
import sys
import zipfile
from pathlib import Path

ASSET_PREFIX = "assets/canary-probe/"
CODE_MARKERS = ("VHCanary", "canary-probe@voidhorizon.browser", "resource://android/assets/canary-probe/")
MANIFEST_MARKERS = ("com.voidhorizon.browser.canary",)
RESOURCE_MARKERS = ("VH Canary",)


def contains(data, text):
    return text.encode("utf-8") in data or text.encode("utf-16-le") in data


def scan(apk):
    """Returns {marker: [where]} for every canary marker found in the APK."""
    found = {}
    with zipfile.ZipFile(apk) as z:
        names = z.namelist()
        assets = [n for n in names if n.startswith(ASSET_PREFIX)]
        if assets:
            found[ASSET_PREFIX] = assets
        for name in names:
            if name.endswith(".dex") and name.startswith("classes"):
                markers = CODE_MARKERS
            elif name == "AndroidManifest.xml":
                markers = MANIFEST_MARKERS
            elif name == "resources.arsc":
                markers = RESOURCE_MARKERS
            else:
                continue
            data = z.read(name)
            for marker in markers:
                if contains(data, marker):
                    found.setdefault(marker, []).append(name)
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--expect-present", action="store_true", help="positive control: every marker must be found")
    args = parser.parse_args(argv)
    if not args.apk.is_file():
        print(f"ERROR: no APK at {args.apk}")
        return 2
    try:
        found = scan(args.apk)
    except zipfile.BadZipFile:
        print(f"ERROR: not an APK: {args.apk}")
        return 2
    every = (ASSET_PREFIX, *CODE_MARKERS, *MANIFEST_MARKERS, *RESOURCE_MARKERS)
    for marker in every:
        where = found.get(marker)
        print(f"{'FOUND ' if where else 'absent'}  {marker}" + (f"  ({', '.join(where[:4])})" if where else ""))
    if args.expect_present:
        missing = [m for m in every if m not in found]
        print("CONTROL OK: every canary marker found" if not missing else f"CONTROL FAILED: not found {missing}")
        return 0 if not missing else 1
    print("CLEAN: no canary probe, hook or package in this APK" if not found else "NOT CLEAN: canary markers present")
    return 0 if not found else 1


if __name__ == "__main__":
    sys.exit(main())
