"""BUG-096: only the reviewed nonexported provider and exact copied-image subtree pass."""
import copy
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
from audit_release import A, ROOT, check_manifest, check_copied_images


class CopyProviderAuditTest(unittest.TestCase):
    def manifest(self):
        return ET.parse(ROOT / "app/build/intermediates/merged_manifests/release/processReleaseManifest/AndroidManifest.xml").getroot()

    def test_current_reviewed_manifest_and_paths(self):
        check_manifest(self.manifest())
        check_copied_images(ET.parse(ROOT / "app/src/main/res/xml/copied_images.xml").getroot())

    def test_provider_scope_cannot_expand(self):
        for key, value in (("exported", "true"), ("authorities", "other.authority"), ("grantUriPermissions", "false")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                root = self.manifest()
                provider = next(p for p in root.findall("application/provider") if p.get(A + "name") == "androidx.core.content.FileProvider")
                provider.set(A + key, value)
                check_manifest(root)

    def test_extra_or_wrong_provider_metadata_is_rejected(self):
        root = self.manifest()
        provider = next(p for p in root.findall("application/provider") if p.get(A + "name") == "androidx.core.content.FileProvider")
        provider.find("meta-data").set(A + "resource", "@xml/broad")
        with self.assertRaises(ValueError):
            check_manifest(root)

    def test_broad_or_extra_paths_are_rejected(self):
        for xml in ('<paths><root-path name="copied" path="."/></paths>',
                    '<paths><cache-path name="copied" path="."/></paths>',
                    '<paths><cache-path name="copied" path="copied-images/"/><files-path name="more" path="."/></paths>'):
            with self.subTest(xml=xml), self.assertRaises(ValueError):
                check_copied_images(ET.fromstring(xml))


if __name__ == "__main__":
    unittest.main()
