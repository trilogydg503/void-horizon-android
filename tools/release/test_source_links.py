"""BUG-059: archive hard-link targets are checked after POSIX normalization."""
import unittest

from acquire_npm_sources import inspect_archive
from test_acquire_npm_sources import HEAD, PREFIX, REPO, archive


class SourceLinkTest(unittest.TestCase):
    def test_hardlink_dotdot_cannot_escape_pinned_root(self):
        for target in (PREFIX + "/../../outside", PREFIX + "/sub/../../outside"):
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "escapes"):
                inspect_archive(archive([("LICENSE", b"text", "file"), ("link", target, "hardlink")]), REPO, HEAD)

    def test_internal_hardlink_remains_recorded_without_following(self):
        target = PREFIX + "/sub/../LICENSE"
        files, links = inspect_archive(archive([("LICENSE", b"text", "file"), ("link", target, "hardlink")]), REPO, HEAD)
        self.assertEqual(files, {"LICENSE": b"text"})
        self.assertEqual(links, [{"path": "link", "target": target, "kind": "hardlink"}])


if __name__ == "__main__":
    unittest.main()
