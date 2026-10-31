"""YouTube Y1 follow-up: the canary app relays the probe's refusal signal names.

VariantHooks.sanitize() logs a new object with whitelisted keys only, so the first live canary
run after youtube-refusal-canary.py logged samples without `refusal`: a real refusal would have
stayed INCONCLUSIVE. Only the two known names pass; anything else is dropped.
"""
from patch_support import apply

apply([
    ("app/src/canary/java/com/voidhorizon/browser/variant/VariantHooks.kt", [
        ('    private val AD_ELEMENTS = setOf("overlay", "preview", "badge", "skip", "companion", "slot", "promoted")\n',
         '    private val AD_ELEMENTS = setOf("overlay", "preview", "badge", "skip", "companion", "slot", "promoted")\n'
         "    /** YouTube Y1: names only (canary_report.py REFUSAL_SIGNALS); page text is never logged. */\n"
         '    private val REFUSAL = setOf("enforcement-element", "ad-blocker-text")\n'),
        ('        out.put("leaks", JSONArray(strings(input.optJSONArray("leaks"), 10).filter { LEAK.matches(it) }))\n',
         '        out.put("leaks", JSONArray(strings(input.optJSONArray("leaks"), 10).filter { LEAK.matches(it) }))\n'
         '        out.put("refusal", JSONArray(strings(input.optJSONArray("refusal"), 4).filter { it in REFUSAL }.distinct()))\n'),
    ]),
])
