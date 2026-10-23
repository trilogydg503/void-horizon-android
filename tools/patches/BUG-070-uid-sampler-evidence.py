"""BUG-070: exit 3 from Watch-UidSockets means "unapproved endpoints found" - keep that evidence."""
from patch_support import apply

apply([
    ("tools/release/release_acceptance.py", [
        ('''    require(result.returncode == 0 and summary is not None, "UID socket sampler failed or produced no summary")
''', '''    # Watch-UidSockets.ps1 exits 3 exactly when it lists UNAPPROVED endpoints: that is a finding
    # to report (the caller fails the run), not a sampler failure that would discard the evidence.
    require(summary is not None and (result.returncode, int(summary[2]) > 0) in ((0, False), (3, True)),
            "UID socket sampler failed or produced no summary")
'''),
    ]),
    ("tools/release/test_release_acceptance.py", [
        ('''class RefusalTest(unittest.TestCase):
''', '''class UidSamplerTest(unittest.TestCase):
    def sample(self, code, text):
        original = ra.subprocess.run
        ra.subprocess.run = lambda *a, **k: SimpleNamespace(returncode=code, stdout=text.encode(), stderr=b"")
        try:
            return ra.uid_sockets(ra.RELEASE, 1, True, SERIAL)
        finally:
            ra.subprocess.run = original

    def test_bug070_unapproved_endpoints_keep_their_evidence(self):
        found = "UNAPPROVED  tcp 203.0.113.9:443  ptr=\\nsummary: 1 remote endpoint(s), 1 unapproved\\n"
        result = self.sample(3, found)
        self.assertEqual((result["unapproved"], result["lines"]), (1, ["UNAPPROVED  tcp 203.0.113.9:443  ptr="]))
        self.assertEqual(self.sample(0, "summary: 0 remote endpoint(s), 0 unapproved\\n")["unapproved"], 0)
        for code, text in ((1, "summary: 0 remote endpoint(s), 0 unapproved\\n"), (0, "summary: 1 remote endpoint(s), 1 unapproved\\n"),
                           (3, "summary: 0 remote endpoint(s), 0 unapproved\\n"), (0, "no summary")):
            with self.subTest(code=code, text=text), self.assertRaisesRegex(ra.Failure, "sampler failed"):
                self.sample(code, text)


class RefusalTest(unittest.TestCase):
'''),
    ]),
])
