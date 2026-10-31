"""YouTube Y1: the canary reports YouTube's ad-blocker refusal as FAIL "REFUSED" (desktop BUG-128).

Before, the refusal screen was classified as a generic player error and the video counted as
INCONCLUSIVE. The probe now reports two signal names (never page text); the report turns any of
them into a FAIL. Canary build type only; debug and release are unchanged.
"""
from patch_support import apply

apply([
    ("app/src/canary/assets/canary-probe/probe.js", [
        ("//      overlay/badge elements), the video position, error/consent screens, and ad\n",
         "//      overlay/badge elements), the video position, error/consent screens, YouTube's\n"
         "//      ad-blocker refusal (signal names only), and ad\n"),
        ('  const CONSENT = "ytm-consent-bump-v2-renderer, ytd-consent-bump-v2-lightbox";\n',
         '  const CONSENT = "ytm-consent-bump-v2-renderer, ytd-consent-bump-v2-lightbox";\n'
         "  // YouTube's ad-blocker refusal (desktop BUG-128, 2026-10-31). Only the names in\n"
         "  // refusalSignals() are reported; the page text never leaves the probe.\n"
         '  const ENFORCEMENT = "ytm-enforcement-message-view-model, ytd-enforcement-message-view-model, yt-enforcement-message-view-model";\n'
         '  const REFUSAL_CONTAINERS = `${ERROR_SCREENS}, ${ENFORCEMENT}, tp-yt-paper-dialog, ytd-popup-container, ytm-popup-container, bottom-sheet-container, #movie_player`;\n'
         "  const REFUSAL_TEXT = /ad ?blockers? (?:violate|are not allowed)|allow youtube ads/i;\n"),
        ("  function newLeaks() {\n",
         "  function refusalSignals() {\n"
         "    const out = [];\n"
         '    if (anyVisible(ENFORCEMENT)) out.push("enforcement-element");\n'
         "    const text = [...document.querySelectorAll(REFUSAL_CONTAINERS)].filter(visible)\n"
         '      .map((e) => (e.innerText || "").slice(0, 2000)).join(" ");\n'
         '    if (REFUSAL_TEXT.test(text)) out.push("ad-blocker-text");\n'
         "    return out;\n"
         "  }\n"
         "\n"
         "  function newLeaks() {\n"),
        ("      state: screenState(),\n",
         "      state: screenState(),\n"
         "      refusal: refusalSignals(),\n"),
    ]),
    ("tools/canary/canary_report.py", [
        ("  FAIL          an ad was observed: player ad state, a visible ad element, or an ad request\n"
         "                the page loaded (an ad endpoint missing from Shield's BLOCK log)\n",
         "  FAIL          an ad was observed: player ad state, a visible ad element, or an ad request\n"
         "                the page loaded (an ad endpoint missing from Shield's BLOCK log); or YouTube\n"
         "                refused playback because of the ad blocker (\"REFUSED: ...\")\n"),
        ('    "error": "player error screen",\n}\n',
         '    "error": "player error screen",\n}\n'
         "# Signal names the probe may report for YouTube's ad-blocker refusal; anything else is ignored.\n"
         'REFUSAL_SIGNALS = ("enforcement-element", "ad-blocker-text")\n'),
        ("    detected = []\n    ad_state = [s for s in samples if s.get(\"ad\")]\n",
         "    detected = []\n"
         "    refusal = sorted({r for s in samples if isinstance(s.get(\"refusal\"), list)\n"
         "                      for r in s[\"refusal\"] if r in REFUSAL_SIGNALS})\n"
         "    if refusal:\n"
         "        # A refusal is a broken video, never INCONCLUSIVE (desktop BUG-128).\n"
         "        detected.append({\"how\": \"REFUSED: YouTube ad-blocker refusal\", \"signals\": refusal})\n"
         "    ad_state = [s for s in samples if s.get(\"ad\")]\n"),
    ]),
])
