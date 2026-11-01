"""Review the existing Copy image provider and path in merged and binary preflights."""
from patch_support import apply

apply([
    ("tools/release/audit_release.py", [
        ('''    require({p.get(A + "name") for p in app.findall("provider")} ==
            {"androidx.startup.InitializationProvider", "org.mozilla.gecko.GeckoClipboardContentProvider"},
            "Unreviewed provider may initialize itself at startup")
''', '''    providers = app.findall("provider")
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
'''),
        ('def main():\n', '''def check_copied_images(root):
    require(root.tag == "paths" and not root.attrib and len(root) == 1 and
            root[0].tag == "cache-path" and not list(root[0]) and
            root[0].attrib == {"name": "copied", "path": "copied-images/"},
            "Copy image provider exposes an unreviewed path")


def main():
'''),
        ('    assets = ROOT / "app/build/intermediates/assets/release/mergeReleaseAssets"\n', '''    image_paths = merger.findall(".//file[@name='copied_images'][@type='xml']")
    require(len(image_paths) == 1 and image_paths[0].get("qualifiers", "") == "",
            "Review qualified/overlaid copied_images resources")
    image_path = Path(image_paths[0].get("path"))
    require(image_path.resolve().is_relative_to(ROOT), "Copy image paths must be project-owned")
    check_copied_images(ET.parse(image_path).getroot())
    print("PASS merged Copy image provider: nonexported, exact authority, copied-images cache only")
    assets = ROOT / "app/build/intermediates/assets/release/mergeReleaseAssets"
'''),
    ]),
    ("tools/release/candidate_preflight.py", [
        ('from audit_release import A, PACKAGE, check_backup, check_manifest\n',
         'from audit_release import A, PACKAGE, check_backup, check_manifest, check_copied_images\n'),
        ('    with contextlib.redirect_stdout(io.StringIO()):\n        check_manifest(manifest)\n', '''    images = next((p for p in app.findall("provider")
                   if p.get(A + "name") == "androidx.core.content.FileProvider"), None)
    require(images is not None, "Missing Copy image provider")
    metadata = images.find("meta-data")
    require(metadata is not None, "Missing Copy image path metadata")
    reference = metadata.get(A + "resource", "")
    require(re.fullmatch(r"@0x[0-9a-fA-F]+", reference), "Missing binary Copy image path reference")
    path = resource_path(resources, reference[1:], "copied_images")
    check_copied_images(read_xml(path))
    metadata.set(A + "resource", "@xml/copied_images")
    with contextlib.redirect_stdout(io.StringIO()):
        check_manifest(manifest)
'''),
    ]),
    ("tools/release/test_release_preparation.py", [
        ('        read = lambda name: ET.parse(ROOT / "app/src/main" / name).getroot()\n', '''        images = next(p for p in app.findall("provider") if p.get(A + "name") == "androidx.core.content.FileProvider")
        images.find("meta-data").set(A + "resource", "@0x3")
        resources += 'resource 0x3 xml/copied_images\n  () (file) res/xml/copied_images.xml type=XML\n'
        read = lambda name: ET.parse(ROOT / "app/src/main" / name).getroot()
'''.replace("xml/copied_images\n", "xml/copied_images\\n").replace("type=XML\n'", "type=XML\\n'")),
    ]),
])
