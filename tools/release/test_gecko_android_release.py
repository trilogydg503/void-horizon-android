"""BUG-071: Android-only Gecko dot releases (notice pins a git commit, FIREFOX-ANDROID tags)."""
import unittest

import gecko_provenance as gecko

COMMIT = "08d23041955657e661eef22c8fdc967735300233"
ANDROID_TAGS = ["FIREFOX-ANDROID_158_0_2_BUILD1", "FIREFOX-ANDROID_158_0_2_RELEASE"]
DESKTOP_TAGS = ["FIREFOX-ANDROID_158_0_BUILD1", "FIREFOX-ANDROID_158_0_RELEASE", "FIREFOX_158_0_BUILD1",
                "FIREFOX_158_0_BUILD2", "FIREFOX_158_0_RELEASE"]


class AndroidReleaseTest(unittest.TestCase):
    def test_release_names_from_desktop_and_android_build_tags(self):
        self.assertEqual(gecko.release_from_tag("FIREFOX_158_0_BUILD2"), "158.0")
        self.assertEqual(gecko.release_from_tag("FIREFOX-ANDROID_158_0_2_BUILD1"), "158.0.2")
        for tag in ("FIREFOX-ANDROID_158_0_2_RELEASE", "FENIX_158_0_2_BUILD1", "FIREFOX-ANDROID_158_BUILD1"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                gecko.release_from_tag(tag)

    def test_notice_tag_must_be_on_the_changeset(self):
        self.assertEqual(gecko.build_tag(DESKTOP_TAGS, "FIREFOX_158_0_BUILD2", "a" * 40), "FIREFOX_158_0_BUILD2")
        with self.assertRaisesRegex(ValueError, "lacks the notice tag"):
            gecko.build_tag(ANDROID_TAGS, "FIREFOX_158_0_BUILD2", COMMIT)

    def test_notice_commit_must_be_the_mapped_commit_and_have_a_build_tag(self):
        self.assertEqual(gecko.build_tag(ANDROID_TAGS, COMMIT, COMMIT), "FIREFOX-ANDROID_158_0_2_BUILD1")
        self.assertEqual(gecko.build_tag(DESKTOP_TAGS, COMMIT, COMMIT), "FIREFOX_158_0_BUILD2")  # desktop preferred
        with self.assertRaisesRegex(ValueError, "differs from the hg"):
            gecko.build_tag(ANDROID_TAGS, COMMIT, "b" * 40)
        with self.assertRaisesRegex(ValueError, "no release build tag"):
            gecko.build_tag(["FIREFOX-ANDROID_158_0_2_RELEASE"], COMMIT, COMMIT)


if __name__ == "__main__":
    unittest.main()
