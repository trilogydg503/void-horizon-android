"""AGP uses an aggregate testsuites wrapper, not a bare testsuite (BUG-072)."""
from pathlib import Path
import tempfile
import unittest

from phone_results import capture_results


class AgpResultTest(unittest.TestCase):
    def capture(self, body):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "copy"
            output.mkdir()
            (root / "TEST-fixture.xml").write_text(body)
            return capture_results(root, output, {})

    def xml(self, *, parent_tests=2, child_tests=1):
        return (f'<testsuites tests="{parent_tests}" failures="0" errors="0" skipped="0">'
                f'<testsuite tests="{child_tests}" failures="0" errors="0" skipped="0">'
                '<properties><property name="device" value="synthetic"/></properties>'
                '<testcase classname="C" name="one"/></testsuite>'
                '<testsuite tests="1" failures="0" errors="0" skipped="0">'
                '<testcase classname="D" name="two"/></testsuite></testsuites>')

    def test_real_agp_wrapper_aggregates_all_classes(self):
        self.assertEqual(self.capture(self.xml()), dict(tests=2, failures=0, errors=0, skipped=0, suites=2))

    def test_parent_totals_must_match_children(self):
        with self.assertRaisesRegex(SystemExit, "invalid"):
            self.capture(self.xml(parent_tests=9))

    def test_parent_cannot_hide_wrong_child_counters(self):
        with self.assertRaisesRegex(SystemExit, "invalid"):
            self.capture(self.xml(child_tests=0))

    def test_empty_or_unknown_wrapper_refused(self):
        for body in ('<testsuites tests="0"/>', '<unknown/>',
                     '<testsuites><testsuites/></testsuites>'):
            with self.subTest(body=body), self.assertRaisesRegex(SystemExit, "invalid"):
                self.capture(body)


if __name__ == "__main__":
    unittest.main()
