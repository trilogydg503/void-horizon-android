"""Read-only release metadata preflight. Run after processReleaseManifest/mergeReleaseResources/mergeReleaseAssets.

This does not run R8, sign, build an APK, install, or prove runtime network/backup behavior.
"""
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
A = "{http://schemas.android.com/apk/res/android}"
PACKAGE = "com.voidhorizon.browser"
DOMAINS = {"root", "file", "database", "sharedpref", "external"}
PERMISSIONS = {
    "INTERNET", "ACCESS_LOCAL_NETWORK", "CAMERA", "RECORD_AUDIO", "ACCESS_COARSE_LOCATION", "ACCESS_FINE_LOCATION",
    "FOREGROUND_SERVICE", "FOREGROUND_SERVICE_MEDIA_PLAYBACK", "ACCESS_NETWORK_STATE",
    "WAKE_LOCK", "MODIFY_AUDIO_SETTINGS",
}
INITIALIZERS = {
    "androidx.emoji2.text.EmojiCompatInitializer", "androidx.lifecycle.ProcessLifecycleInitializer",
    "androidx.profileinstaller.ProfileInstallerInitializer",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_manifest(manifest):
    require(manifest.get("package") == PACKAGE, "Wrong release package")
    require(manifest.find("instrumentation") is None, "Instrumentation leaked into release")
    app = manifest.find("application")
    require(app is not None, "Missing application")
    for name, value in {"allowBackup": "false", "usesCleartextTraffic": "false",
                        "fullBackupContent": "@xml/backup_rules",
                        "dataExtractionRules": "@xml/data_extraction_rules"}.items():
        require(app.get(A + name) == value, f"Unexpected application {name}")
    require(app.get(A + "debuggable", "false") == "false", "Release is debuggable")
    require(app.get(A + "testOnly", "false") == "false", "Release is test-only")
    require(app.get(A + "networkSecurityConfig") is None, "Unreviewed network security override")
    actual = {node.get(A + "name") for node in manifest.findall("uses-permission")}
    expected = {"android.permission." + p for p in PERMISSIONS} | {PACKAGE + ".DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"}
    require(actual == expected, "Release permission set changed")
    exports = []
    for node in app:
        if node.tag not in {"activity", "activity-alias", "service", "receiver", "provider"}:
            continue
        name = node.get(A + "name")
        # Missing exported is accepted only when no intent filter can change its default.
        exported = node.get(A + "exported")
        require(exported is not None or node.find("intent-filter") is None,
                f"Ambiguous component export: {name}")
        if exported == "true":
            exports.append(name)
            if name == PACKAGE + ".MainActivity":
                require(node.tag == "activity", "Wrong launcher component type")
            else:
                require(name == "androidx.profileinstaller.ProfileInstallReceiver" and node.tag == "receiver" and
                        node.get(A + "permission") == "android.permission.DUMP", f"Unreviewed exported component: {name}")
    require(set(exports) == {PACKAGE + ".MainActivity", "androidx.profileinstaller.ProfileInstallReceiver"},
            "Reviewed export set changed")
    provider = next((p for p in app.findall("provider") if p.get(A + "name") == "androidx.startup.InitializationProvider"), None)
    require(provider is not None, "Missing reviewed Startup provider")
    providers = app.findall("provider")
    require(len(providers) == 3 and {p.get(A + "name") for p in providers} ==
            {"androidx.startup.InitializationProvider", "org.mozilla.gecko.GeckoClipboardContentProvider",
             "androidx.core.content.FileProvider"}, "Unreviewed provider may initialize itself at startup")
    images = next(p for p in providers if p.get(A + "name") == "androidx.core.content.FileProvider")
    require(images.get(A + "authorities") == PACKAGE + ".images" and
            images.get(A + "exported") == "false" and images.get(A + "grantUriPermissions") == "true",
            "Copy image provider authority/export/grant policy changed")
    require(len(images) == 1 and images[0].tag == "meta-data" and
            images[0].attrib == {A + "name": "android.support.FILE_PROVIDER_PATHS",
                                A + "resource": "@xml/copied_images"},
            "Copy image provider path metadata changed")
    actual_initializers = {n.get(A + "name") for n in provider.findall("meta-data")}
    require(actual_initializers == INITIALIZERS, "Startup initializer set changed")
    print(f"PASS release manifest: {len(actual)} permissions, reviewed exports and initializers")


def check_backup(section):
    require(not section.findall("include"), "Backup include overrides exclusion-only policy")
    excluded = {n.get("domain") for n in section.findall("exclude") if n.get("path") == "."}
    require(DOMAINS <= excluded, "Current credential-protected storage domains are not all excluded")


def check_copied_images(root):
    require(root.tag == "paths" and not root.attrib and len(root) == 1 and
            root[0].tag == "cache-path" and not list(root[0]) and
            root[0].attrib == {"name": "copied", "path": "copied-images/"},
            "Copy image provider exposes an unreviewed path")


def main():
    manifest = ROOT / "app/build/intermediates/merged_manifests/release/processReleaseManifest/AndroidManifest.xml"
    check_manifest(ET.parse(manifest).getroot())
    merger = ET.parse(ROOT / "app/build/intermediates/incremental/release/mergeReleaseResources/merger.xml").getroot()
    for name in ("backup_rules", "data_extraction_rules"):
        files = merger.findall(f".//file[@name='{name}'][@type='xml']")
        require(len(files) == 1 and files[0].get("qualifiers", "") == "", f"Review qualified/overlaid {name} resources")
        path = Path(files[0].get("path"))
        require(path.resolve().is_relative_to(ROOT), "Backup rules must be project-owned")
        rules = ET.parse(path).getroot()
        if name == "backup_rules":
            require(rules.tag == "full-backup-content", "Wrong legacy backup schema")
            check_backup(rules)
        else:
            require(rules.tag == "data-extraction-rules", "Wrong modern backup schema")
            for mode in ("cloud-backup", "device-transfer"):
                section = rules.find(mode)
                require(section is not None, f"Missing {mode} rules")
                check_backup(section)
        print(f"PASS merged resource selection: {path.relative_to(ROOT)}")
    image_paths = merger.findall(".//file[@name='copied_images'][@type='xml']")
    require(len(image_paths) == 1 and image_paths[0].get("qualifiers", "") == "",
            "Review qualified/overlaid copied_images resources")
    image_path = Path(image_paths[0].get("path"))
    require(image_path.resolve().is_relative_to(ROOT), "Copy image paths must be project-owned")
    check_copied_images(ET.parse(image_path).getroot())
    print("PASS merged Copy image provider: nonexported, exact authority, copied-images cache only")
    assets = ROOT / "app/build/intermediates/assets/release/mergeReleaseAssets"
    shield = assets / "shield"
    info = json.loads((shield / "engine-info.json").read_text(encoding="utf-8"))
    require(hashlib.sha256((shield / "engine.bin").read_bytes()).hexdigest() == info["engineSha256"], "Shield engine hash mismatch")
    require(not info["update"].get("fixtureSources") and info["update"]["inputs"].get("extra") is None,
            "Debug fixture input leaked into release")
    require(not (shield / "update/extra.txt").exists(), "Debug fixture asset leaked into release")
    # easylist.to lists plus exactly one uBlock filters URL (owner request 2026-12-01).
    reviewed = lambda s: (urlsplit(s["url"]).scheme == "https" and urlsplit(s["url"]).hostname == "easylist.to") or \
        s["url"] == "https://ublockorigin.github.io/uAssets/filters/filters.min.txt"
    require(all(reviewed(s) for s in info["update"]["sources"]) and len(info["update"]["sources"]) == 3,
            "Unreviewed list update sources")
    for relative in ("gecko/engine-prefs.json", "notices/notices.json", "shield/manifest.json",
                     "shield/engine-info.json", "shield/engine.bin"):
        require((assets / relative).read_bytes() == (ROOT / "app/src/main/assets" / relative).read_bytes(),
                f"Release asset overlay changed {relative}")
    recipes = [info, info["strict"], *info["selectionVariants"].values()]
    require(len(recipes) == 6, "Missing bundled list-selection recipe")
    for recipe in recipes:
        name = recipe.get("engineFile", "engine.bin")
        require(name.startswith("engine") and "/" not in name and "\\" not in name and name.endswith(".bin"), "Unexpected engine filename")
        payload = (shield / name).read_bytes()
        require(hashlib.sha256(payload).hexdigest() == recipe["engineSha256"], "Recipe engine digest mismatch")
        require(payload == (ROOT / "app/src/main/assets/shield" / name).read_bytes(), "Recipe release overlay mismatch")
        # BUG-113: each recipe's pop-up rules, hash-checked, identical to main, no debug fixture rule.
        popup = recipe.get("popup") or {}
        popup_name = popup.get("file", "")
        require(re.fullmatch(r"popup(-[a-z0-9]+)*\.txt", popup_name) is not None, "Unexpected pop-up rule filename")
        popup_bytes = (shield / popup_name).read_bytes()
        require(hashlib.sha256(popup_bytes).hexdigest() == popup.get("sha256"), "Pop-up rule digest mismatch")
        require(popup_bytes == (ROOT / "app/src/main/assets/shield" / popup_name).read_bytes(), "Pop-up rule overlay mismatch")
        # EasyList alone brings ~2,750 pop-up rules; uBlock filters (always on) ~100.
        require(b"/popup-ad/" not in popup_bytes and popup.get("rules", 0) > 50, "Pop-up rules missing or fixture rule leaked")
        update = recipe["update"]
        require(not update.get("fixtureSources") and update["inputs"].get("extra") is None, "Recipe contains fixture inputs")
        require(2 <= len(update["sources"]) <= 4 and all(reviewed(s) for s in update["sources"]) and
                update["sources"][-1]["url"] == "https://ublockorigin.github.io/uAssets/filters/filters.min.txt", "Unreviewed recipe source")
    print("PASS merged release assets: 6 recipe hashes/overlays (engines and pop-up rules), live list sources, "
          "offline notices/prefs, no fixture inputs")
    print("LIMIT: device-protected storage is unused; adding it requires new device_* exclusions.")
    print("NOT RUN: R8 output, signed APK, OEM backup/transfer, release device/network/media checks.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, ET.ParseError) as error:
        raise SystemExit(f"FAIL release preflight: {error}")
