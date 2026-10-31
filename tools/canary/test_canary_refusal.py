"""YouTube Y1: YouTube's ad-blocker refusal is a FAIL, never INCONCLUSIVE (python -m unittest discover -s tools\\canary)."""
import unittest

import canary_report as cr
from test_canary_report import PATTERNS, VID, playing, sample


class RefusalTests(unittest.TestCase):
    def verdict(self, samples):
        return cr.video_verdict(VID, samples, [], PATTERNS)

    def test_enforcement_element_is_refused_fail(self):
        s = [sample(i * 1000, 0.0, state="error", refusal=["enforcement-element"]) for i in range(10)]
        r = self.verdict(s)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertTrue(r["detectedBy"][0]["how"].startswith("REFUSED:"))
        self.assertEqual(r["detectedBy"][0]["signals"], ["enforcement-element"])

    def test_refusal_text_beats_the_generic_error_state(self):
        s = playing(5, state="error")
        s[2]["refusal"] = ["ad-blocker-text"]
        r = self.verdict(s)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertEqual(r["detectedBy"][0]["signals"], ["ad-blocker-text"])

    def test_refusal_after_content_played_is_still_fail(self):
        s = playing()
        s[-1]["refusal"] = ["enforcement-element", "ad-blocker-text"]
        r = self.verdict(s)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertEqual(r["detectedBy"][0]["signals"], ["ad-blocker-text", "enforcement-element"])

    def test_unknown_or_malformed_signals_are_ignored(self):
        s = playing()
        s[1]["refusal"] = ["page text that must never be reported"]
        s[2]["refusal"] = "ad-blocker-text"
        self.assertEqual(self.verdict(s)["verdict"], "PASS")

    def test_plain_error_without_refusal_stays_inconclusive(self):
        r = self.verdict(playing(5, state="error", refusal=[]))
        self.assertEqual(r["verdict"], "INCONCLUSIVE")
        self.assertEqual(r["reason"], "player error screen")

    def test_samples_from_older_probes_have_no_refusal_field(self):
        self.assertEqual(self.verdict(playing())["verdict"], "PASS")

    def test_overall_run_fails_on_one_refusal(self):
        self.assertEqual(cr.overall(["PASS", "FAIL", "PASS"]), "FAIL")


class RelayTests(unittest.TestCase):
    """The first live run lost `refusal` in the canary app's whitelist; keep all three in step."""

    def test_probe_app_and_report_name_the_same_signals(self):
        root = cr.ROOT
        probe = (root / "app/src/canary/assets/canary-probe/probe.js").read_text(encoding="utf-8")
        hooks = (root / "app/src/canary/java/com/voidhorizon/browser/variant/VariantHooks.kt").read_text(encoding="utf-8")
        self.assertIn("refusal: refusalSignals()", probe)
        self.assertIn('out.put("refusal"', hooks)
        for name in cr.REFUSAL_SIGNALS:
            self.assertIn(f'"{name}"', probe)
            self.assertIn(f'"{name}"', hooks)


if __name__ == "__main__":
    unittest.main()
