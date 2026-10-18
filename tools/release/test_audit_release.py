"""Security regressions: reject unsafe manifest/backup changes using disposable XML trees."""
import copy
import unittest
import xml.etree.ElementTree as ET
from audit_release import A, ROOT, check_backup, check_manifest


class ReleasePolicyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = ET.parse(ROOT / "app/build/intermediates/merged_manifests/release/processReleaseManifest/AndroidManifest.xml").getroot()

    def reject_attribute(self, name, value):
        changed = copy.deepcopy(self.manifest)
        changed.find("application").set(A + name, value)
        with self.assertRaises(ValueError):
            check_manifest(changed)

    def test_debug_build_is_rejected(self):
        self.reject_attribute("debuggable", "true")

    def test_cleartext_override_is_rejected(self):
        self.reject_attribute("usesCleartextTraffic", "true")

    def test_backup_enabled_is_rejected(self):
        self.reject_attribute("allowBackup", "true")

    def test_receiver_without_privileged_permission_is_rejected(self):
        changed = copy.deepcopy(self.manifest)
        receiver = changed.find("application/receiver")
        receiver.attrib.pop(A + "permission")
        with self.assertRaises(ValueError):
            check_manifest(changed)

    def test_new_exported_service_is_rejected(self):
        changed = copy.deepcopy(self.manifest)
        ET.SubElement(changed.find("application"), "service", {A + "name": "unreviewed.Service", A + "exported": "true"})
        with self.assertRaises(ValueError):
            check_manifest(changed)

    def test_partial_backup_exclusion_is_rejected(self):
        with self.assertRaises(ValueError):
            check_backup(ET.fromstring('<cloud-backup><exclude domain="file" path="."/></cloud-backup>'))

    def test_new_nonexported_startup_provider_is_rejected(self):
        changed = copy.deepcopy(self.manifest)
        ET.SubElement(changed.find("application"), "provider", {A + "name": "unreviewed.Provider", A + "exported": "false"})
        with self.assertRaises(ValueError):
            check_manifest(changed)


if __name__ == "__main__":
    unittest.main()
