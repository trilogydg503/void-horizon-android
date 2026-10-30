"""A normal test result or missing refusal marker cannot establish safe refusal."""
import unittest
import re
from pathlib import Path
from check_bookmark_guard_refusal import refused


class GuardRefusalTest(unittest.TestCase):
    def test_active_wrappers_follow_the_configured_runner(self):
        root = Path(__file__).resolve().parents[2]
        runner = re.search(r'testInstrumentationRunner = "([^"]+)"', (root / 'app/build.gradle.kts').read_text(encoding='utf-8')).group(1)
        for name in ('Test-PrivateTabs.ps1', 'Test-SessionRestore.ps1'):
            self.assertIn('.test/' + runner, (root / 'tools/fixtures' / name).read_text(encoding='utf-8'))
        self.assertIn('-e listener com.voidhorizon.browser.BookmarkGuardCleanup',
                      (root / 'tools/fixtures/Test-SessionRestore.ps1').read_text(encoding='utf-8'))
    def test_explicit_refusal_without_test_execution(self):
        self.assertTrue(refused('INSTRUMENTATION_RESULT: stream=REFUSED: bookmark isolation failed; No tests started.'))
    def test_absent_and_executed_tests_are_rejected(self):
        self.assertFalse(refused('OK (3 tests)'))
        self.assertFalse(refused('REFUSED: bookmark isolation failed; No tests started.\nINSTRUMENTATION_STATUS: test=ran'))


if __name__ == '__main__':
    unittest.main()
