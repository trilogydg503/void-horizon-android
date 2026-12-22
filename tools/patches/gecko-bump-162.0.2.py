"""Pin GeckoView 162.0.2 (162.0.20261218144139; owner: "there's an engine update out. lets get updated and run the
gates", 2026-12-21). POM revision b9752a64d66f = FIREFOX_162_0_2_BUILD1 / FIREFOX-ANDROID_162_0_2_BUILD1 (git
240969af5975; hg json-rev, Lando and the GitHub tag agree). Stability release, no security advisory listed for it:
SVG text tab crash (Bug 2103866), reversed right-to-left text (2104849), blank page after a link (2104051), WebRTC
fingerprint case (2106541), fetch() upload streaming off (2106544). Android audio backend change: cubeb AAudio asks
AudioManager for sample rate / buffer size (2099037), so Audio is King checks are owner-confirmed for this bump.
POM dependency set and api.txt identical to 162.0.1; AAR file list, manifest and proguard.txt identical.
"""
from patch_support import apply
apply([('gradle/libs.versions.toml', [('geckoview = "162.0.20261214154921"', 'geckoview = "162.0.20261218144139"')])])
