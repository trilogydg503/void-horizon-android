"""A normal test result or missing refusal marker cannot establish safe refusal."""
import unittest
from check_bookmark_guard_refusal import refused


class GuardRefusalTest(unittest.TestCase):
    def test_explicit_refusal_without_test_execution(self):
        self.assertTrue(refused('INSTRUMENTATION_RESULT: stream=REFUSED: bookmark isolation failed; No tests started.'))
    def test_absent_and_executed_tests_are_rejected(self):
        self.assertFalse(refused('OK (3 tests)'))
        self.assertFalse(refused('REFUSED: bookmark isolation failed; No tests started.\nINSTRUMENTATION_STATUS: test=ran'))


if __name__ == '__main__':
    unittest.main()
