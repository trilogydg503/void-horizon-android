"""BUG-118: make_notices.py accepted a --gecko-tag the app's LicencesTest rejects.

GeckoView 162.0's POM revision carries only Android tags (FIREFOX-ANDROID_162_0_BUILD2). The generator wrote
that tag into notices.json; on the phone LicencesTest#noticesNameEveryShippedLicenceWithItsText requires
FIREFOX_... or a 40-character git revision, so the full suite failed 20 minutes in. The generator now refuses
any other value up front, with the same pattern as the test, and says to pass the exact revision instead.
"""
from patch_support import apply

apply([
    ("tools/licenses/make_notices.py", [
        ('''`--gecko-tag` is the Firefox source tag of the pinned GeckoView (shown as its source location).
''', '''`--gecko-tag` is the Firefox source tag of the pinned GeckoView (shown as its source location): a
`FIREFOX_...` tag or the exact 40-character git revision, the forms LicencesTest accepts. For a release
tagged only `FIREFOX-ANDROID_...` (e.g. GeckoView 162.0), pass the tag's git revision (BUG-118).
'''),
        ('''    args = parser.parse_args()
    text = build(Path(args.report), args.gecko_tag)
''', '''    args = parser.parse_args()
    if not re.fullmatch(r"FIREFOX_[A-Za-z0-9_]+|[0-9a-f]{40}", args.gecko_tag):
        fail(f"--gecko-tag {args.gecko_tag!r} is not a FIREFOX_... tag or a 40-character git revision "
             "(LicencesTest rejects it); for an Android-only tag pass its exact git revision (BUG-118)")
    text = build(Path(args.report), args.gecko_tag)
'''),
    ]),
])
