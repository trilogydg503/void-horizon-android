"""BUG-072: phone-suite success requires fresh, complete instrumentation evidence."""
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import run_phone_suite as suite
from phone_results import capture_results, result_snapshot


class ResultEvidenceTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.folder = Path(self.temporary.name) / "results"
        self.output = Path(self.temporary.name) / "captured"
        self.folder.mkdir()
        self.output.mkdir()

    def report(self, name="one", cases=None, **overrides):
        cases = cases if cases is not None else [("com.voidhorizon.browser.FixtureTest", "passes", None)]
        attrs = dict(tests=str(len(cases)), failures=str(sum(c[2] == "failure" for c in cases)),
                     errors=str(sum(c[2] == "error" for c in cases)), skipped=str(sum(c[2] == "skipped" for c in cases)))
        attrs.update(overrides)
        root = ET.Element("testsuite", attrs)
        for class_name, method, outcome in cases:
            case = ET.SubElement(root, "testcase", classname=class_name, name=method)
            if outcome:
                ET.SubElement(case, outcome)
        path = self.folder / f"TEST-{name}.xml"
        path.write_bytes(ET.tostring(root))
        return path

    def capture(self, previous=None, selected=None):
        return capture_results(self.folder, self.output, previous or {}, selected)

    def test_missing_reports_refused(self):
        with self.assertRaisesRegex(SystemExit, "missing"):
            self.capture()

    def test_unchanged_previous_report_refused_and_preserved(self):
        path = self.report()
        with self.assertRaisesRegex(SystemExit, "stale"):
            self.capture(result_snapshot(self.folder))
        self.assertEqual((self.output / path.name).read_bytes(), path.read_bytes())

    def test_same_contents_rewritten_by_current_run_are_fresh(self):
        import os
        path = self.report()
        before = result_snapshot(self.folder)
        stamp = path.stat().st_mtime_ns
        os.utime(path, ns=(stamp + 1_000_000_000, stamp + 1_000_000_000))
        self.assertEqual(self.capture(before)["tests"], 1)

    def test_every_report_contributes_to_total(self):
        first = self.report()
        second = self.report("two", [("com.voidhorizon.browser.OtherTest", "passes", None)])
        self.assertEqual(self.capture(), dict(tests=2, failures=0, errors=0, skipped=0, suites=2))
        self.assertEqual({p.name for p in self.output.iterdir()}, {first.name, second.name})

    def test_failure_in_earlier_report_cannot_be_hidden_by_last_report(self):
        self.report(cases=[("com.voidhorizon.browser.FixtureTest", "fails", "failure")])
        self.report("two", [("com.voidhorizon.browser.OtherTest", "passes", None)])
        with self.assertRaisesRegex(SystemExit, "failures/errors"):
            self.capture()

    def test_errors_and_all_skipped_and_empty_reports_refused(self):
        for outcome in ("error", "skipped", None):
            with self.subTest(outcome=outcome):
                cases = [("C", "test", outcome)] if outcome else []
                self.report(cases=cases)
                with self.assertRaisesRegex(SystemExit, "no executed tests|failures/errors"):
                    self.capture()

    def test_partial_skips_remain_visible(self):
        self.report(cases=[("C", "pass", None), ("C", "skip", "skipped")])
        self.assertEqual(self.capture()["skipped"], 1)

    def test_forged_counts_refused(self):
        for attrs in ({"tests": "9"}, {"failures": "1"}, {"errors": "-1"}, {"tests": "invalid"}):
            with self.subTest(attrs=attrs):
                self.report(**attrs)
                with self.assertRaisesRegex(SystemExit, "invalid"):
                    self.capture()

    def test_malformed_xml_refused_and_preserved(self):
        path = self.folder / "TEST-bad.xml"
        path.write_text("<broken>")
        with self.assertRaisesRegex(SystemExit, "invalid"):
            self.capture()
        self.assertTrue((self.output / path.name).is_file())

    def test_duplicate_identity_in_multiple_reports_refused(self):
        self.report()
        self.report("two")
        with self.assertRaisesRegex(SystemExit, "duplicate"):
            self.capture()

    def test_focus_and_restart_filter_must_match_actual_cases(self):
        self.report()
        self.assertEqual(self.capture(selected="com.voidhorizon.browser.FixtureTest")["tests"], 1)
        self.assertEqual(self.capture(selected="com.voidhorizon.browser.FixtureTest#passes")["tests"], 1)
        for selected in ("com.voidhorizon.browser.OtherTest", "com.voidhorizon.browser.FixtureTest#other"):
            with self.subTest(selected=selected), self.assertRaisesRegex(SystemExit, "selected"):
                self.capture(selected=selected)


class MissingEvidenceTest(unittest.TestCase):
    def run_fake(self, mode):
        # Exercise the runner itself with no phone, process, fixture, or network access.
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "logs" / "run"
            fake_process = SimpleNamespace(poll=lambda: None, terminate=lambda: None, wait=lambda **_: None)
            fake_socket = SimpleNamespace(connect_ex=lambda _: 1)
            socket_context = unittest.mock.MagicMock()
            socket_context.__enter__.return_value = fake_socket
            gradle_batches = 0

            def adb(argv, **_):
                if argv[1:3] == ["devices", "-l"]:
                    return "List of devices attached\nOTHER device model:Pixel_10\nFAKE device model:Pixel_9a\n"
                if "sha256sum" in argv:
                    return "a" * 64 + "  profile-file\n"
                return ""

            def run(argv, **_):
                nonlocal gradle_batches
                if str(argv[0]).endswith("gradlew.bat"):
                    gradle_batches += 1
                    if mode != "missing" and (gradle_batches == 1 or mode == "complete"):
                        results = root / "app/build/outputs/androidTest-results/connected/debug"
                        results.mkdir(parents=True, exist_ok=True)
                        class_name = "HttpExceptionTest" if gradle_batches == 2 else "FixtureTest"
                        method = "restartScope" if gradle_batches == 2 else "passes"
                        (results / "TEST-fixture.xml").write_text(
                            '<testsuite tests="1" failures="0" errors="0" skipped="0">'
                            f'<testcase classname="com.voidhorizon.browser.{class_name}" name="{method}"/>'
                            '</testsuite>')
                return SimpleNamespace(returncode=0)

            with patch.object(suite, "ROOT", root), \
                    patch("sys.argv", ["run_phone_suite.py", "--output", str(output)]), \
                    patch.object(suite.subprocess, "check_output", side_effect=adb), \
                    patch.object(suite.subprocess, "Popen", return_value=fake_process), \
                    patch.object(suite.subprocess, "run", side_effect=run), \
                    patch.object(suite.time, "sleep"), \
                    patch("builtins.print"), \
                    patch("socket.socket", return_value=socket_context):
                if mode == "complete":
                    suite.main()
                    self.assertTrue((output / "restart-results/TEST-fixture.xml").is_file())
                    self.assertIn("FixtureTest", (output / "TEST-fixture.xml").read_text())
                else:
                    with self.assertRaisesRegex(SystemExit, "result|XML|evidence"):
                        suite.main()
            report = json.loads((output / "summary.json").read_text())
            self.assertTrue(report["profile_unchanged"])
            return report

    def test_successful_commands_without_xml_cannot_pass(self):
        self.assertEqual(self.run_fake("missing")["status"], "FAIL")

    def test_restart_must_produce_fresh_evidence(self):
        report = self.run_fake("stale_restart")
        self.assertEqual(report["tests"]["tests"], 1)
        self.assertEqual(report["status"], "FAIL")
        self.assertIn("stale", report["failure"])

    def test_full_and_restart_results_are_retained_separately(self):
        report = self.run_fake("complete")
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["tests"]["tests"], 1)
        self.assertEqual(report["restart_tests"]["tests"], 1)


class InterruptedRunRecoveryTest(unittest.TestCase):
    """BUG-108: a killed run's recovery files block a normal run; --recover clears them."""
    LEFT = "vh-bookmarks-set-aside-1 vh-owner-session.json vh-run-started.txt\n"

    def run_fake(self, extra, listings, changed, missing=False):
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
                    return "List of devices attached\nOTHER device model:Pixel_10\nFAKE device model:Pixel_9a\n"
                if any("ls no_backup" in str(part) for part in argv):
                    return listings.pop(0)
                if "sha256sum" in argv:
                    hashed.append(argv)
                    if missing and len(hashed) <= len(suite.FILES) and argv[-1].endswith("bookmarks.json"):
                        raise suite.subprocess.CalledProcessError(1, argv)
                    return ("b" if changed and len(hashed) > len(suite.FILES) else "a") * 64 + "  file\n"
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

            with patch.object(suite, "ROOT", root), \
                    patch("sys.argv", ["run_phone_suite.py", "--output", str(output), *extra]), \
                    patch.object(suite.subprocess, "check_output", side_effect=adb), \
                    patch.object(suite.subprocess, "Popen", return_value=fake_process), \
                    patch.object(suite.subprocess, "run", side_effect=run), \
                    patch.object(suite.time, "sleep"), \
                    patch("builtins.print"), \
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
        error, report, gradle, _ = self.run_fake(["--recover"], [self.LEFT, "vh-bookmarks-set-aside-1\n"], changed=True)
        self.assertIsNone(error)
        self.assertEqual(report["status"], "RECOVERED")
        self.assertFalse(report["profile_unchanged"])
        self.assertEqual(report["recovery_files_before"], ["vh-owner-session.json", "vh-run-started.txt"])
        self.assertEqual(report["recovery_files_after"], [])
        self.assertEqual(report["audits"], {})
        self.assertEqual(len(gradle), 1)
        self.assertIn("-Pandroid.testInstrumentationRunnerArguments.class=" + suite.RECOVERY_CLASS, gradle[0])

    def test_recover_starts_when_a_killed_run_left_a_file_set_aside(self):
        error, report, _, _ = self.run_fake(["--recover"], [self.LEFT, ""], changed=True, missing=True)
        self.assertIsNone(error)
        self.assertEqual(report["status"], "RECOVERED")

    def test_recover_with_nothing_to_recover_refuses(self):
        error, report, gradle, _ = self.run_fake(["--recover"], ["vh-bookmarks-set-aside-1\n"], changed=False)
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
    unittest.main()
