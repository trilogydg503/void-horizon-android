"""BUG-108: an interrupted phone run's fixture visits must not fail the next run.

1. HttpExceptionTest.warning() checks only visits recorded since its own submit.
2. FixtureHistoryCleanup keeps an interrupted run's start (InterruptedRunMarker, new file) so the
   next completed run's cleanup also removes that run's test-only visits.
3. run_phone_suite.py refuses a normal run while a killed run's recovery files remain and offers
   `--recover`, which runs one profile-independent class and lets the guards put the files back.
4. Host tests for the runner's refusal and recovery paths.
"""
from patch_support import apply

TEST = "app/src/androidTest/java/com/voidhorizon/browser/HttpExceptionTest.kt"
CLEANUP = "app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt"
RUNNER = "tools/release/run_phone_suite.py"
HOST_TESTS = "tools/release/test_phone_suite_results.py"

apply([
    (TEST, [
        ('    private fun warning(tab: BrowserTab, host: String, run: String) {\n'
         '        compose.runOnIdle { app.tabs().select(tab); tab.submit(address(host, run)) }\n',
         '    private fun warning(tab: BrowserTab, host: String, run: String) {\n'
         '        val since = System.currentTimeMillis()\n'
         '        compose.runOnIdle { app.tabs().select(tab); tab.submit(address(host, run)) }\n'),
        ('        assertTrue("warning recorded as a real visit", app.history().entries.none { it.url.contains("run=$run") })\n',
         '        // BUG-108: only this submit counts; a killed earlier run may have left the same address.\n'
         '        // A new visit to an old entry refreshes its lastVisited, so it is still caught.\n'
         '        assertTrue("warning recorded as a real visit",\n'
         '            app.history().entries.none { it.url.contains("run=$run") && it.lastVisited >= since })\n'),
    ]),
    (CLEANUP, [
        (' * Registered for every run in app/build.gradle.kts. A run killed midway leaves its\n'
         ' * fixture entries; the owner can delete them in the History panel.\n',
         ' * Registered for every run in app/build.gradle.kts. A run killed midway leaves its\n'
         ' * fixture entries until the next completed run, which cleans up since the killed run\'s\n'
         ' * start (BUG-108, InterruptedRunMarker).\n'),
        ('        started = System.currentTimeMillis()\n',
         '        started = InterruptedRunMarker.begin(System.currentTimeMillis())\n'),
        ('        OwnerBookmarkGuard.restore()\n    }\n',
         '        OwnerBookmarkGuard.restore()\n'
         '        InterruptedRunMarker.finish() // Only after every restore above has completed.\n    }\n'),
    ]),
    (RUNNER, [
        ('"""Run all debug phone tests and server audits while preserving owner files."""\n',
         '"""Run all debug phone tests and server audits while preserving owner files.\n\n'
         'BUG-108: a run killed midway leaves recovery files in the debug app\'s no_backup folder. A normal\n'
         'run then refuses to start; run once with --recover, which runs one profile-independent class so\n'
         'the guards put the owner files back and remove the killed run\'s test-only history visits.\n'
         '"""\n'),
        ("FILES = ('session.json', 'bookmarks.json', 'downloads.json', 'history.json')\n",
         "FILES = ('session.json', 'bookmarks.json', 'downloads.json', 'history.json')\n"
         "PACKAGE = 'com.voidhorizon.browser.debug'\n"
         "RECOVERY_CLASS = 'com.voidhorizon.browser.HistoryStoreTest'  # temporary folders only\n"),
        ("    parser.add_argument('--restart-only', action='store_true', help='Verify HTTP exception expiry after a previous full run')\n"
         "    args = parser.parse_args()\n",
         "    parser.add_argument('--restart-only', action='store_true', help='Verify HTTP exception expiry after a previous full run')\n"
         "    parser.add_argument('--recover', action='store_true', help='After a killed run: restore owner files; no audits')\n"
         "    args = parser.parse_args()\n"
         "    require(not (args.recover and args.restart_only), '--recover cannot be combined with --restart-only')\n"),
        ("        return {f: adb('shell','run-as','com.voidhorizon.browser.debug','sha256sum','files/profile/'+f).split()[0] for f in FILES}\n"
         "    before = hashes()\n",
         "        return {f: adb('shell','run-as',PACKAGE,'sha256sum','files/profile/'+f).split()[0] for f in FILES}\n"
         "    def leftovers():\n"
         "        listing = adb('shell', f\"run-as {PACKAGE} sh -c 'ls no_backup 2>/dev/null; true'\")\n"
         "        return sorted(n for n in listing.split() if n.startswith('vh-owner-') or n == 'vh-run-started.txt')\n"
         "    left = leftovers()\n"
         "    if args.recover:\n"
         "        require(left, 'No interrupted-run recovery files on the phone; nothing to recover')\n"
         "        args.class_name = args.class_name or RECOVERY_CLASS\n"
         "    else:\n"
         "        require(not left, 'An interrupted run left recovery files (' + ', '.join(left) +\n"
         "                '); run once with --recover first (BUG-108)')\n"
         "    before = hashes()\n"),
        ("        report['profile_unchanged'] = before == after\n"
         "        if before != after:\n"
         "            report['status'] = 'FAIL'\n",
         "        report['profile_unchanged'] = before == after\n"
         "        remaining = leftovers() if args.recover else []\n"
         "        if args.recover:\n"
         "            # BUG-108: recovery changes the files back to the killed run's start, so no equality check.\n"
         "            report['recovery_files_before'], report['recovery_files_after'] = left, remaining\n"
         "            report['status'] = 'RECOVERED' if report['status'] == 'PASS' and not remaining else 'FAIL'\n"
         "        elif before != after:\n"
         "            report['status'] = 'FAIL'\n"),
        ("        require(before == after, 'Protected owner files changed')\n",
         "        require(args.recover or before == after, 'Protected owner files changed')\n"
         "        require(not remaining, 'Recovery files remain on the phone: ' + ', '.join(remaining))\n"),
    ]),
    (HOST_TESTS, [
        ('\n\nif __name__ == "__main__":\n',
         '''

class InterruptedRunRecoveryTest(unittest.TestCase):
    """BUG-108: a killed run's recovery files block a normal run; --recover clears them."""
    LEFT = "vh-bookmarks-set-aside-1 vh-owner-session.json vh-run-started.txt\\n"

    def run_fake(self, extra, listings, changed):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "logs" / "run"
            fake_process = SimpleNamespace(poll=lambda: None, terminate=lambda: None, wait=lambda **_: None)
            socket_context = unittest.mock.MagicMock()
            socket_context.__enter__.return_value = SimpleNamespace(connect_ex=lambda _: 1)
            listings = list(listings)
            hashed = []
            gradle = []

            def adb(argv, **_):
                if argv[1:3] == ["devices", "-l"]:
                    return "List of devices attached\\nFAKE device model:Fixture\\n"
                if any("ls no_backup" in str(part) for part in argv):
                    return listings.pop(0)
                if "sha256sum" in argv:
                    hashed.append(argv)
                    return ("b" if changed and len(hashed) > len(suite.FILES) else "a") * 64 + "  file\\n"
                return ""

            def run(argv, **_):
                if str(argv[0]).endswith("gradlew.bat"):
                    gradle.append(argv)
                    results = root / "app/build/outputs/androidTest-results/connected/debug"
                    results.mkdir(parents=True, exist_ok=True)
                    (results / "TEST-fixture.xml").write_text(
                        '<testsuite tests="1" failures="0" errors="0" skipped="0">'
                        '<testcase classname="com.voidhorizon.browser.HistoryStoreTest" name="passes"/>'
                        '</testsuite>')
                return SimpleNamespace(returncode=0)

            with patch.object(suite, "ROOT", root), \\
                    patch("sys.argv", ["run_phone_suite.py", "--output", str(output), *extra]), \\
                    patch.object(suite.subprocess, "check_output", side_effect=adb), \\
                    patch.object(suite.subprocess, "Popen", return_value=fake_process), \\
                    patch.object(suite.subprocess, "run", side_effect=run), \\
                    patch.object(suite.time, "sleep"), \\
                    patch("builtins.print"), \\
                    patch("socket.socket", return_value=socket_context):
                error = None
                try:
                    suite.main()
                except SystemExit as raised:
                    error = str(raised)
            summary = output / "summary.json"
            report = json.loads(summary.read_text()) if summary.is_file() else None
            return error, report, gradle, hashed

    def test_normal_run_refuses_before_touching_the_phone(self):
        error, report, gradle, hashed = self.run_fake([], [self.LEFT], changed=False)
        self.assertIn("--recover", error)
        self.assertIn("vh-run-started.txt", error)
        self.assertNotIn("vh-bookmarks-set-aside", error)
        self.assertIsNone(report)
        self.assertEqual(gradle, [])
        self.assertEqual(hashed, [])

    def test_recover_runs_one_safe_class_and_accepts_the_restored_files(self):
        error, report, gradle, _ = self.run_fake(["--recover"], [self.LEFT, "vh-bookmarks-set-aside-1\\n"], changed=True)
        self.assertIsNone(error)
        self.assertEqual(report["status"], "RECOVERED")
        self.assertFalse(report["profile_unchanged"])
        self.assertEqual(report["recovery_files_before"], ["vh-owner-session.json", "vh-run-started.txt"])
        self.assertEqual(report["recovery_files_after"], [])
        self.assertEqual(report["audits"], {})
        self.assertEqual(len(gradle), 1)
        self.assertIn("-Pandroid.testInstrumentationRunnerArguments.class=" + suite.RECOVERY_CLASS, gradle[0])

    def test_recover_with_nothing_to_recover_refuses(self):
        error, report, gradle, _ = self.run_fake(["--recover"], ["vh-bookmarks-set-aside-1\\n"], changed=False)
        self.assertIn("nothing to recover", error)
        self.assertEqual(gradle, [])

    def test_recovery_files_that_remain_fail(self):
        error, report, _, _ = self.run_fake(["--recover"], [self.LEFT, self.LEFT], changed=True)
        self.assertIn("remain", error)
        self.assertEqual(report["status"], "FAIL")

    def test_recover_cannot_skip_the_restart_rules(self):
        error, _, gradle, _ = self.run_fake(["--recover", "--restart-only"], [], changed=False)
        self.assertIn("--restart-only", error)
        self.assertEqual(gradle, [])


if __name__ == "__main__":
'''),
    ]),
])
