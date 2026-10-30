"""Check every new bundled recipe in merged release assets, not just the default."""
from patch_support import apply
apply([('tools/release/audit_release.py', [
    ('''    print("PASS merged release assets: engine hash, live list sources, offline notices/prefs, no fixture inputs")''', '''    recipes = [info, info["strict"], *info["selectionVariants"].values()]
    require(len(recipes) == 6, "Missing bundled list-selection recipe")
    for recipe in recipes:
        name = recipe.get("engineFile", "engine.bin")
        require(name.startswith("engine") and "/" not in name and "\\\\" not in name and name.endswith(".bin"), "Unexpected engine filename")
        payload = (shield / name).read_bytes()
        require(hashlib.sha256(payload).hexdigest() == recipe["engineSha256"], "Recipe engine digest mismatch")
        require(payload == (ROOT / "app/src/main/assets/shield" / name).read_bytes(), "Recipe release overlay mismatch")
        update = recipe["update"]
        require(not update.get("fixtureSources") and update["inputs"].get("extra") is None, "Recipe contains fixture inputs")
        require(1 <= len(update["sources"]) <= 3 and all(urlsplit(s["url"]).scheme == "https" and
                urlsplit(s["url"]).hostname == "easylist.to" for s in update["sources"]), "Unreviewed recipe source")
    print("PASS merged release assets: 6 recipe hashes/overlays, live list sources, offline notices/prefs, no fixture inputs")'''),
])])
