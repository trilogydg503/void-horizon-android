"""BUG-081: execute the actual fixture JS, including refused delivery."""
import importlib.util
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]


class FixtureAckTest(unittest.TestCase):
    def test_actual_prompt_and_context_helpers_require_http_204(self):
        for name in ('prompt_server', 'context_server'):
            with self.subTest(name=name):
                path = ROOT / 'tools/fixtures' / (name + '.py')
                spec = importlib.util.spec_from_file_location(name, path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                result = subprocess.run(['node', str(ROOT / 'tools/fixtures/check_report_ack.mjs')],
                                        input=module.script('fixture-ack', ''), text=True,
                                        capture_output=True, encoding='utf-8', timeout=15)
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
