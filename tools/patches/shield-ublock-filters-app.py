"""App, release-tooling and phone-test side of the uBlock filters list in Horizon Shield (owner request
2026-12-01; tools/patches/shield-ublock-filters.py is the Shield side).

- The built-in extension's version goes up, so GeckoView installs the new bundle over the old one.
- Release audit, self-traffic watcher and offline notices accept exactly one new list source,
  https://ublockorigin.github.io/uAssets/filters/filters.min.txt (GPL-3.0).
- Phone tests expect the new rulesets and list sets."""
from patch_support import apply

UBLOCK = "https://ublockorigin.github.io/uAssets/filters/filters.min.txt"

apply([
    ("app/src/main/assets/shield/manifest.json", [
        ('''  "version": "0.5.1",
  "description": "VOID HORIZON built-in content blocker: Ghostery adblocker engine (MPL-2.0) with EasyList + EasyPrivacy (bundled; updated in the app from easylist.to) and uBlock Origin YouTube rules/scriptlets (GPL-3.0).",''',
         '''  "version": "0.6.0",
  "description": "VOID HORIZON built-in content blocker: Ghostery adblocker engine (MPL-2.0) with EasyList + EasyPrivacy (bundled; updated in the app from easylist.to), uBlock filters (GPL-3.0; updated from ublockorigin.github.io) and uBlock Origin scriptlets (GPL-3.0).",'''),
    ]),
    # The debug manifest equals the main one apart from its fixture match patterns.
    ("app/src/debug/assets/shield/manifest.json", [
        ('''  "version": "0.5.1",
  "description": "VOID HORIZON built-in content blocker: Ghostery adblocker engine (MPL-2.0) with EasyList + EasyPrivacy (bundled; updated in the app from easylist.to) and uBlock Origin YouTube rules/scriptlets (GPL-3.0).",''',
         '''  "version": "0.6.0",
  "description": "VOID HORIZON built-in content blocker: Ghostery adblocker engine (MPL-2.0) with EasyList + EasyPrivacy (bundled; updated in the app from easylist.to), uBlock filters (GPL-3.0; updated from ublockorigin.github.io) and uBlock Origin scriptlets (GPL-3.0).",'''),
    ]),
    ("tools/release/audit_release.py", [
        ('''    require(all(urlsplit(s["url"]).scheme == "https" and urlsplit(s["url"]).hostname == "easylist.to"
                for s in info["update"]["sources"]) and len(info["update"]["sources"]) == 2, "Unreviewed list update sources")''',
         '''    # easylist.to lists plus exactly one uBlock filters URL (owner request 2026-12-01).
    reviewed = lambda s: (urlsplit(s["url"]).scheme == "https" and urlsplit(s["url"]).hostname == "easylist.to") or \\
        s["url"] == "''' + UBLOCK + '''"
    require(all(reviewed(s) for s in info["update"]["sources"]) and len(info["update"]["sources"]) == 3,
            "Unreviewed list update sources")'''),
        ('''        require(1 <= len(update["sources"]) <= 3 and all(urlsplit(s["url"]).scheme == "https" and
                urlsplit(s["url"]).hostname == "easylist.to" for s in update["sources"]), "Unreviewed recipe source")''',
         '''        require(2 <= len(update["sources"]) <= 4 and all(reviewed(s) for s in update["sources"]) and
                update["sources"][-1]["url"] == "''' + UBLOCK + '''", "Unreviewed recipe source")'''),
    ]),
    ("tools/spike/Watch-UidSockets.ps1", [
        ('''        # Horizon Shield list updates (owner-approved 2026-10-14).
        "easylist.to"''', '''        # Horizon Shield list updates (owner-approved 2026-10-14).
        "easylist.to",
        # uBlock filters list updates (owner request 2026-12-01, desktop BUG-143 parity).
        "ublockorigin.github.io"'''),
    ]),
    ("tools/licenses/make_notices.py", [
        ('''    for item in lists["lists"]:
        components.append({''', '''    for item in lists["lists"]:
        if item.get("format") == "ublock":
            components.append({
                "name": item["title"], "version": item["version"], "licence": "GPL-3.0",
                "source": item["url"],
                "note": f"Filter list data in Horizon Shield, in Balanced and Strict. Attribution: "
                        f"{item['attribution']}. Newer versions are downloaded from ublockorigin.github.io "
                        f"while the app is open.",
            })
            continue
        components.append({'''),
        ('''        "note": f"Data in Horizon Shield (Ghostery's resources.json conversion), run as page scripts on "
                f"YouTube. Upstream: {ubo['upstream']}. Attribution: {ubo['attribution']}.",''',
         '''        "note": f"Data in Horizon Shield (Ghostery's resources.json conversion), run as page scripts on "
                f"the sites filter rules name (YouTube only with Remove YouTube video ads). "
                f"Upstream: {ubo['upstream']}. Attribution: {ubo['attribution']}.",'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/EngineStartupTest.kt", [
        ('''        assertEquals("EasyList + EasyPrivacy + uBlock YouTube + debug fixture rules", (status as ShieldStatus.Active).ruleset)''',
         '''        assertEquals("EasyList + EasyPrivacy + uBlock filters + uBlock YouTube + debug fixture rules", (status as ShieldStatus.Active).ruleset)'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/ListSelectionTest.kt", [
        ('''        assertEquals(listOf("EasyPrivacy", "uBlock filters (YouTube subset)"), updates.lists!!.lists.map { it.title })''',
         '''        assertEquals(listOf("EasyPrivacy", "uBlock filters", "uBlock filters (YouTube subset)"), updates.lists!!.lists.map { it.title })'''),
    ]),
])
