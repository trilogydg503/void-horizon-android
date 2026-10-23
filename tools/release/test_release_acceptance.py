"""Release acceptance harness tests: fake ADB only, never a phone, profile or network."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import release_acceptance as ra
import release_fixture_server as fixture
from source_bundle import ROOT


def result(text="", code=0):
    return SimpleNamespace(returncode=code, stdout=text.encode(), stderr=b"")


class FakeAdb:
    """Answers by matching the command's tail; records every call."""

    def __init__(self, answers):
        self.answers, self.calls = answers, []

    def __call__(self, argv, **_):
        self.calls.append(argv)
        joined = " ".join(str(a) for a in argv[1:])
        for key, value in self.answers.items():
            if key in joined:
                return value if isinstance(value, SimpleNamespace) else result(value)
        return result("")


SERIAL = "SERIAL1"
DEVICES = "List of devices attached\nSERIAL1 device product:x model:Pixel_9a\n"
PM_LIST = f"package:{ra.DEBUG} uid:10234\n"
DUMP = "versionName=0.1.0-debug\nversionCode=1 minSdk=26\npkgFlags=[ HAS_CODE DEBUGGABLE ALLOW_CLEAR_USER_DATA ]\nfirstInstallTime=2026-10-12 lastUpdateTime=2026-10-19\n"
SIGNED_DEBUG = "Verifies\nNumber of signers: 1\nSigner #1 certificate DN: C=US, O=Android, CN=Android Debug\nSigner #1 certificate SHA-256 digest: " + "a" * 64 + "\n"
SIGNED_RELEASE = "Verifies\nNumber of signers: 1\nSigner #1 certificate DN: CN=VOID HORIZON\nSigner #1 certificate SHA-256 digest: " + "B" * 64 + "\n"


class DeviceSelectionTest(unittest.TestCase):
    def test_exactly_one_or_explicit_serial(self):
        self.assertEqual(ra.select_serial("adb", FakeAdb({"devices": DEVICES}), {}), SERIAL)
        two = DEVICES + "SERIAL2 device\nSERIAL3 unauthorized\n"
        with self.assertRaisesRegex(ra.Failure, "Exactly one"):
            ra.select_serial("adb", FakeAdb({"devices": two}), {})
        self.assertEqual(ra.select_serial("adb", FakeAdb({"devices": two}), {"ANDROID_SERIAL": "SERIAL2"}), "SERIAL2")
        for serial in ("SERIAL3", "MISSING"):
            with self.subTest(serial=serial), self.assertRaisesRegex(ra.Failure, "not an authorized"):
                ra.select_serial("adb", FakeAdb({"devices": two}), {"ANDROID_SERIAL": serial})
        with self.assertRaisesRegex(ra.Failure, "Exactly one"):
            ra.select_serial("adb", FakeAdb({"devices": "List of devices attached\n"}), {})

    def test_every_command_names_the_serial_and_failures_are_failures(self):
        fake = FakeAdb({"getprop": "17", "boom": result("", 1)})
        device = ra.Device("adb", SERIAL, fake)
        self.assertEqual(device.shell("getprop ro.build.version.release"), "17")
        self.assertEqual(fake.calls[0][1:3], ["-s", SERIAL])
        with self.assertRaisesRegex(ra.Failure, "ADB operation failed"):
            device.shell("boom")


class PackageTest(unittest.TestCase):
    def device(self, **answers):
        return ra.Device("adb", SERIAL, FakeAdb({"pm list packages": PM_LIST, "dumpsys package": DUMP,
                                                 "pm path": "package:/data/app/x/base.apk\n", **answers}))

    def test_package_identity(self):
        info = ra.package_info(self.device(), ra.DEBUG)
        self.assertEqual((info["uid"], info["version_name"], info["debuggable"], info["apk_path"]),
                         ("10234", "0.1.0-debug", True, "/data/app/x/base.apk"))
        release_dump = DUMP.replace(" DEBUGGABLE", "")
        self.assertFalse(ra.package_info(self.device(**{"dumpsys package": release_dump}), ra.DEBUG)["debuggable"])

    def test_missing_or_split_install_refused(self):
        with self.assertRaisesRegex(ra.Failure, "not installed"):
            ra.package_info(self.device(**{"pm list packages": ""}), ra.DEBUG)
        with self.assertRaisesRegex(ra.Failure, "split"):
            ra.package_info(self.device(**{"pm path": "package:/a/base.apk\npackage:/a/split_x.apk\n"}), ra.DEBUG)

    def test_media_session_parsing(self):
        playing = f"Sessions Stack:\n    {ra.DEBUG}/media (userId=0)\n      state=PlaybackState {{state=PLAYING(3)\n"
        other = "Sessions Stack:\n    com.other/media (userId=0)\n      state=PlaybackState {state=PLAYING(3)\n"
        self.assertTrue(ra.media_playing(self.device(**{"media_session": playing}), ra.DEBUG))
        self.assertFalse(ra.media_playing(self.device(**{"media_session": other}), ra.DEBUG))

    def test_profile_hashes_are_debug_only_and_never_assume(self):
        with self.assertRaisesRegex(ra.Failure, "debug-only"):
            ra.profile_hashes(self.device(), ra.RELEASE)
        device = self.device(**{"run-as": "c" * 64 + "  files/profile/x\n"})
        self.assertEqual(set(ra.profile_hashes(device, ra.DEBUG).values()), {"c" * 64})
        with self.assertRaisesRegex(ra.Failure, "Cannot hash"):
            ra.profile_hashes(self.device(**{"run-as": "run-as: package not debuggable"}), ra.DEBUG)
        self.assertEqual(set(ra.profile_hashes(self.device(**{"run-as": "sha256sum: x: No such file or directory"}), ra.DEBUG).values()), {"absent"})


class CertificateAndPreflightTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="release-acceptance-", dir=ROOT / "logs")
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)

    def test_certificate_parsing(self):
        self.assertTrue(ra.certificates(SIGNED_DEBUG)["android_debug"])
        self.assertEqual(ra.certificates(SIGNED_RELEASE), {"sha256": "b" * 64, "dn": "CN=VOID HORIZON", "android_debug": False})
        for text in (SIGNED_RELEASE.replace("Verifies\n", ""), SIGNED_RELEASE + SIGNED_RELEASE.splitlines()[-1].replace("#1", "#2") + "\n"):
            with self.subTest(text=text[:20]), self.assertRaises(ra.Failure):
                ra.certificates(text)

    def report(self, **changes):
        data = {"status": "PREFLIGHT_PASS_DEVICE_NOT_RUN", "package": ra.RELEASE, "apk_sha256": "1" * 64,
                "certificate_sha256": "b" * 64, "project_commit": "f" * 40, **changes}
        path = self.work / "preflight.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_preflight_binding(self):
        signer = ra.certificates(SIGNED_RELEASE)
        self.assertEqual(ra.preflight_binding(self.report(), "1" * 64, signer)["certificate_sha256"], "b" * 64)
        for changes, message in (({"status": "FAIL"}, "not a release"), ({"package": ra.DEBUG}, "not a release"),
                                 ({"apk_sha256": "2" * 64}, "APK differs"), ({"certificate_sha256": "c" * 64}, "signer differs")):
            with self.subTest(changes=changes), self.assertRaisesRegex(ra.Failure, message):
                ra.preflight_binding(self.report(**changes), "1" * 64, signer)
        debug = ra.certificates(SIGNED_DEBUG)
        with self.assertRaisesRegex(ra.Failure, "signer differs"):
            ra.preflight_binding(self.report(certificate_sha256="a" * 64), "1" * 64, debug)


class AuditTest(unittest.TestCase):
    manifest = fixture.manifest()

    def rows(self, run="r1", skip=(), extra=()):
        rows = [{"t": 1, "port": 8721, "path": "/release.html", "run": run, "control": None},
                {"t": 2, "port": 8721, "path": "/ok/done", "run": run, "control": None}]
        for control in self.manifest["controls"]:
            if control["expect"] == "allowed" and control["name"] not in skip:
                rows.append({"t": 2, "port": control["port"], "path": control["path"], "run": run, "control": control["name"]})
        return rows + list(extra)

    def test_pass_and_failures(self):
        self.assertTrue(ra.audit_fixture(self.rows(), "r1", self.manifest)["pass"])
        leak = {"t": 3, "port": 8722, "path": "/beacon.js", "run": "r1", "control": "blocked-script"}
        self.assertFalse(ra.audit_fixture(self.rows(extra=[leak]), "r1", self.manifest)["pass"])
        self.assertFalse(ra.audit_fixture(self.rows(skip={"allowed-frame"}), "r1", self.manifest)["pass"])
        twice = self.rows() + [self.rows()[0]]
        self.assertFalse(ra.audit_fixture(twice, "r1", self.manifest)["pass"])
        stray = {"t": 3, "port": 8722, "path": "/surprise", "run": "r1", "control": None}
        self.assertFalse(ra.audit_fixture(self.rows(extra=[stray]), "r1", self.manifest)["pass"])
        # Another run's leak is not attributed to this run.
        self.assertTrue(ra.audit_fixture(self.rows(extra=[dict(leak, run="other")]), "r1", self.manifest)["pass"])

    def test_manifest_covers_types_and_avoids_reserved_port(self):
        controls = self.manifest["controls"]
        self.assertEqual(len({c["name"] for c in controls}), len(controls))
        self.assertTrue({c["port"] for c in controls} <= set(ra.PORTS) and ra.RESERVED not in ra.PORTS)
        blocked = {c["type"] for c in controls if c["expect"] == "blocked"}
        self.assertTrue({"script", "image", "xmlhttprequest", "sub_frame", "websocket"} <= blocked)
        self.assertTrue(all("/ok/" in c["path"] for c in controls if c["expect"] == "allowed"))

    def test_fully_drawn_parsing(self):
        line = f"10-19 11:00:00.000 I ActivityTaskManager: Fully drawn {ra.RELEASE}/{ra.ACTIVITY}: +1s234ms\n"
        self.assertEqual(ra.fully_drawn_ms(line, ra.RELEASE), 1234)
        self.assertEqual(ra.fully_drawn_ms(line.replace("+1s234ms", "+567ms"), ra.RELEASE), 567)
        self.assertIsNone(ra.fully_drawn_ms(line, ra.DEBUG))


class UidSamplerTest(unittest.TestCase):
    def sample(self, code, text):
        original = ra.subprocess.run
        ra.subprocess.run = lambda *a, **k: SimpleNamespace(returncode=code, stdout=text.encode(), stderr=b"")
        try:
            return ra.uid_sockets(ra.RELEASE, 1, True, SERIAL)
        finally:
            ra.subprocess.run = original

    def test_bug070_unapproved_endpoints_keep_their_evidence(self):
        found = "UNAPPROVED  tcp 203.0.113.9:443  ptr=\nsummary: 1 remote endpoint(s), 1 unapproved\n"
        result = self.sample(3, found)
        self.assertEqual((result["unapproved"], result["lines"]), (1, ["UNAPPROVED  tcp 203.0.113.9:443  ptr="]))
        self.assertEqual(self.sample(0, "summary: 0 remote endpoint(s), 0 unapproved\n")["unapproved"], 0)
        for code, text in ((1, "summary: 0 remote endpoint(s), 0 unapproved\n"), (0, "summary: 1 remote endpoint(s), 1 unapproved\n"),
                           (3, "summary: 0 remote endpoint(s), 0 unapproved\n"), (0, "no summary")):
            with self.subTest(code=code, text=text), self.assertRaisesRegex(ra.Failure, "sampler failed"):
                self.sample(code, text)


class RefusalTest(unittest.TestCase):
    def args(self, **changes):
        base = {"mode": "release", "output": str(ROOT / "logs/release-acceptance-test-never"), "preflight": None,
                "release_profile_is_test_profile": False, "adb": "adb", "sdk_tools": ".", "java": "java",
                "node": "node", "cold_runs": 1, "socket_seconds": 1}
        return SimpleNamespace(**{**base, **changes})

    def forbidden(self, *_, **__):
        self.fail("No ADB/SDK command may run before the refusal")

    def test_release_mode_refused_without_candidate_and_acknowledgement(self):
        for changes in ({}, {"preflight": "x.json"}, {"release_profile_is_test_profile": True}):
            with self.subTest(changes=changes), self.assertRaisesRegex(ra.Failure, "Release mode needs"):
                ra.run(self.args(**changes), runner=self.forbidden)
        self.assertFalse((ROOT / "logs/release-acceptance-test-never").exists())

    def test_output_must_be_new_and_under_logs(self):
        for output in (str(ROOT / "README.md"), str(ROOT / "logs"), str(ROOT / "elsewhere")):
            with self.subTest(output=output), self.assertRaisesRegex(ra.Failure, "new folder under logs"):
                ra.run(self.args(mode="dry", output=output), runner=self.forbidden)

    def test_existing_reverse_mapping_is_preserved(self):
        device = ra.Device("adb", SERIAL, FakeAdb({"reverse --list": "UsbFfs tcp:8721 tcp:8721\n"}))
        with tempfile.TemporaryDirectory(dir=ROOT / "logs") as temp:
            session = ra.Session(device, Path(temp))
            with self.assertRaisesRegex(ra.Failure, "Existing reverse mapping"):
                session.start_fixtures()
            self.assertIsNone(session.server)
            self.assertEqual(session.mapped, [])


if __name__ == "__main__":
    unittest.main()
