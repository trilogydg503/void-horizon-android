"""Host tests for the release-cleanliness scanner (python -m unittest discover -s tools\\canary)."""
import tempfile
import unittest
import zipfile
from pathlib import Path

import check_release_clean as crc


def apk(path, entries):
    with zipfile.ZipFile(path, "w") as z:
        for name, data in entries.items():
            z.writestr(name, data)
    return path


class ScanTests(unittest.TestCase):
    def test_clean_release_shape_has_no_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = apk(Path(tmp, "release.apk"), {
                "classes.dex": b"VHEngine com.voidhorizon.browser.variant.VariantHooks",
                "AndroidManifest.xml": "com.voidhorizon.browser".encode("utf-16-le"),
                "resources.arsc": b"VOID HORIZON",
                "assets/shield/engine.bin": b"x",
            })
            self.assertEqual(crc.scan(p), {})
            self.assertEqual(crc.main([str(p)]), 0)
            self.assertEqual(crc.main([str(p), "--expect-present"]), 1)

    def test_every_marker_is_found_in_utf8_or_utf16(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = apk(Path(tmp, "canary.apk"), {
                "classes2.dex": b"..VHCanary..canary-probe@voidhorizon.browser..resource://android/assets/canary-probe/..",
                "AndroidManifest.xml": "com.voidhorizon.browser.canary".encode("utf-16-le"),
                "resources.arsc": b"VH Canary",
                "assets/canary-probe/probe.js": b"//",
            })
            found = crc.scan(p)
            self.assertIn("assets/canary-probe/", found)
            self.assertEqual(found["VHCanary"], ["classes2.dex"])
            self.assertEqual(crc.main([str(p)]), 1)
            self.assertEqual(crc.main([str(p), "--expect-present"]), 0)

    def test_marker_outside_scanned_files_is_ignored_and_bad_input_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = apk(Path(tmp, "other.apk"), {"assets/notes.txt": b"VHCanary"})
            self.assertEqual(crc.scan(p), {})
            bad = Path(tmp, "bad.apk")
            bad.write_bytes(b"not a zip")
            self.assertEqual(crc.main([str(bad)]), 2)
            self.assertEqual(crc.main([str(Path(tmp, "missing.apk"))]), 2)


if __name__ == "__main__":
    unittest.main()
