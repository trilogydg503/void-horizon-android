"""BUG-108 follow-up: a killed run can leave an owner file set aside (seen: bookmarks.json absent).
The runner's hash step must record it as missing instead of crashing, so --recover can start
and the end-of-run comparison still completes and writes its summary.
"""
from patch_support import apply

apply([
    ("tools/release/run_phone_suite.py", [
        ("    def hashes():\n"
         "        return {f: adb('shell','run-as',PACKAGE,'sha256sum','files/profile/'+f).split()[0] for f in FILES}\n",
         "    def hashes():\n"
         "        def one(name):\n"
         "            try:\n"
         "                return adb('shell','run-as',PACKAGE,'sha256sum','files/profile/'+name).split()[0]\n"
         "            except subprocess.CalledProcessError:\n"
         "                return 'missing'  # BUG-108: a killed run can leave a file set aside\n"
         "        return {f: one(f) for f in FILES}\n"),
    ]),
    ("tools/release/test_phone_suite_results.py", [
        ("                if \"sha256sum\" in argv:\n"
         "                    hashed.append(argv)\n"
         "                    return (\"b\" if changed and len(hashed) > len(suite.FILES) else \"a\") * 64 + \"  file\\n\"\n",
         "                if \"sha256sum\" in argv:\n"
         "                    hashed.append(argv)\n"
         "                    if missing and len(hashed) <= len(suite.FILES) and argv[-1].endswith(\"bookmarks.json\"):\n"
         "                        raise suite.subprocess.CalledProcessError(1, argv)\n"
         "                    return (\"b\" if changed and len(hashed) > len(suite.FILES) else \"a\") * 64 + \"  file\\n\"\n"),
        ("    def run_fake(self, extra, listings, changed):\n",
         "    def run_fake(self, extra, listings, changed, missing=False):\n"),
        ("    def test_recover_with_nothing_to_recover_refuses(self):\n",
         "    def test_recover_starts_when_a_killed_run_left_a_file_set_aside(self):\n"
         "        error, report, _, _ = self.run_fake([\"--recover\"], [self.LEFT, \"\"], changed=True, missing=True)\n"
         "        self.assertIsNone(error)\n"
         "        self.assertEqual(report[\"status\"], \"RECOVERED\")\n"
         "\n"
         "    def test_recover_with_nothing_to_recover_refuses(self):\n"),
    ]),
])
