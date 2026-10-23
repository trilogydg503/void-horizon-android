"""BUG-069: release tools must not rely on `assert` for safety (stripped by `python -O`)."""
import ast
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class SafetyGuardTest(unittest.TestCase):
    def test_no_assert_statements_in_release_tools(self):
        offenders = []
        for path in sorted(HERE.glob("*.py")):
            if path.name.startswith("test_"):
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            offenders += [f"{path.name}:{node.lineno}" for node in ast.walk(tree) if isinstance(node, ast.Assert)]
        self.assertEqual(offenders, [], "Use an explicit check that raises instead of assert")

    def test_signing_keys_are_git_ignored(self):
        ignored = (HERE.parents[1] / ".gitignore").read_text(encoding="utf-8").split()
        for pattern in ("*.jks", "*.keystore", "*.p12", "*.pfx"):
            self.assertIn(pattern, ignored)


if __name__ == "__main__":
    unittest.main()
