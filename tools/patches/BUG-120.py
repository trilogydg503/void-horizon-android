"""BUG-120: INSTALL.md (added 2026-12-16, ffa2cd7) was never added to the reviewed root files, so the release
preflight refused every later commit with "Unreviewed project root path". Review it in, and test all tracked paths."""
from patch_support import apply

apply([
    ("tools/release/source_bundle.py", [
        ('''"README.md", "HANDOFF.md", "Bug Tracker.md",
              "build.gradle.kts"''', '''"README.md", "HANDOFF.md", "Bug Tracker.md",
              "INSTALL.md", "build.gradle.kts"'''),
    ]),
    ("tools/release/test_source_bundle.py", [
        ('''    def test_archive_case_collision_is_rejected(self):
''', '''    def test_every_tracked_project_path_is_reviewed(self):
        """BUG-120: a new root document must be reviewed in here, not discovered by a release preflight."""
        listed = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True).stdout
        names = [n for n in listed.decode("utf-8").split("\\0") if n]
        self.assertIn("README.md", names)
        for name in names:
            with self.subTest(name=name):
                project_name(name)

    def test_archive_case_collision_is_rejected(self):
'''),
    ]),
])
