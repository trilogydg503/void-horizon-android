"""BUG-103: the pref check silently read the base release's source for a dot-release GeckoView."""
from patch_support import apply

apply([('tools/gecko/check_gecko_prefs.py', [
    (
        '''    python tools\\gecko\\check_gecko_prefs.py --ref FIREFOX_158_0_BUILD1

Exit codes: 0 all prefs found, 1 missing pref(s) or error.
''',
        '''    python tools\\gecko\\check_gecko_prefs.py --ref FIREFOX_159_0_1_BUILD1

GeckoView's version string does not name its Firefox dot release (159.0.1 is published as
159.0.<buildid>), so without --ref the check refuses to guess once a dot-release tag exists.

Exit codes: 0 all prefs found, 1 missing pref(s) or error.
''',
    ),
    (
        '''def derive_ref(version):
    """158.0.20261007201254 -> newest FIREFOX_158_0_BUILDn tag that exists."""
    major, minor = version.split(".")[:2]
''',
        '''def dot_release_tags(major, minor):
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
''',
    ),
])])
