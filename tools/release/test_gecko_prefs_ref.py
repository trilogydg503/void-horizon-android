"""BUG-103: the pref check must not read the base release's source for a dot-release GeckoView."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gecko"))
import check_gecko_prefs as prefs  # noqa: E402

VERSION = "159.0.20261102144711"


def tags(*existing, error=None):
    def fetch(ref, _path):
        if error:
            return None, error
        return ("text", None) if ref in existing else (None, "HTTP 404")
    return mock.patch.object(prefs, "fetch", fetch)


class DeriveRefTest(unittest.TestCase):
    def test_newest_build_when_no_dot_release_exists(self):
        with tags("FIREFOX_159_0_BUILD1", "FIREFOX_159_0_BUILD2"):
            self.assertEqual(prefs.derive_ref(VERSION), "FIREFOX_159_0_BUILD2")

    def test_desktop_dot_release_refuses_to_guess(self):
        with tags("FIREFOX_159_0_BUILD1", "FIREFOX_159_0_1_BUILD1"), self.assertRaisesRegex(SystemExit, "FIREFOX_159_0_1_BUILD1"):
            prefs.derive_ref(VERSION)

    def test_android_only_dot_release_with_a_gap_refuses_to_guess(self):
        with tags("FIREFOX_158_0_BUILD2", "FIREFOX-ANDROID_158_0_2_BUILD1"), self.assertRaisesRegex(SystemExit, "FIREFOX-ANDROID_158_0_2_BUILD1"):
            prefs.derive_ref("158.0.20261021001945")

    def test_network_failure_is_not_read_as_no_dot_release(self):
        with tags(error="timed out"), self.assertRaisesRegex(SystemExit, "could not check"):
            prefs.derive_ref(VERSION)


if __name__ == "__main__":
    unittest.main()
