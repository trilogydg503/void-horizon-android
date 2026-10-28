"""Host tests for the YouTube canary verdicts (python -m unittest discover -s tools\\canary)."""
import json
import tempfile
import unittest
from pathlib import Path

import canary_report as cr

PATTERNS = cr.load_patterns()
VID = "dQw4w9WgXcQ"


def sample(t, pos, **kw):
    s = {"phase": "sample", "host": "m.youtube.com", "v": VID, "t": t, "ad": False, "adEls": [], "state": "ok",
         "leaks": [], "pos": pos, "dur": 212.0, "paused": False, "muted": True, "ended": False, "rs": 4}
    s.update(kw)
    return s


def playing(n=40, **kw):
    return [sample(i * 1000, float(i), **kw) for i in range(n)]


def log_line(t, tag, text):
    return f"{t:.3f}  4242  4250 I {tag}: {text}"


class VerdictTests(unittest.TestCase):
    def verdict(self, samples, blocks=()):
        return cr.video_verdict(VID, samples, list(blocks), PATTERNS)

    def test_played_without_ads_is_pass(self):
        r = self.verdict(playing())
        self.assertEqual(r["verdict"], "PASS")
        self.assertGreaterEqual(r["playback"]["advancedSeconds"], 15)

    def test_player_ad_state_is_fail_and_says_how(self):
        s = playing()
        s[3]["ad"] = True
        r = self.verdict(s)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertIn("player ad state", r["detectedBy"][0]["how"])

    def test_visible_ad_element_is_fail(self):
        s = playing()
        s[5]["adEls"] = ["overlay", "skip"]
        r = self.verdict(s)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertEqual(r["detectedBy"][0]["elements"], ["overlay", "skip"])

    def test_allowed_ad_request_is_fail_unless_shield_blocked_it(self):
        # Firefox lists blocked requests in Resource Timing too (seen on the phone 2026-10-27).
        s = playing()
        s[2]["leaks"] = ["m.youtube.com/api/stats/ads"]
        self.assertEqual(self.verdict(s)["verdict"], "FAIL")
        blocked = [{"t": 1, "kind": "block", "type": "image", "url": "m.youtube.com/api/stats/ads"}]
        self.assertEqual(self.verdict(s, blocked)["verdict"], "PASS")

    def test_ad_beats_inconclusive_states(self):
        s = playing(5)
        s[1]["ad"] = True
        s[2]["state"] = "consent"
        self.assertEqual(self.verdict(s)["verdict"], "FAIL")

    def test_inconclusive_cases_never_pass(self):
        self.assertEqual(self.verdict([])["verdict"], "INCONCLUSIVE")
        for state in ("consent", "bot", "unavailable", "error"):
            s = playing()
            s[10]["state"] = state
            r = self.verdict(s)
            self.assertEqual(r["verdict"], "INCONCLUSIVE", state)
            self.assertIn(cr.INCONCLUSIVE_STATES[state], r["reason"])
        stuck = [sample(i * 1000, 0.0, paused=True) for i in range(60)]
        r = self.verdict(stuck)
        self.assertEqual(r["verdict"], "INCONCLUSIVE")
        self.assertIn("did not play", r["reason"])

    def test_ad_time_does_not_count_as_content_playback(self):
        s = [sample(i * 1000, float(i % 5), ad=False) for i in range(5)] + [sample(9000 + i, 100.0 + i, ad=True) for i in range(30)]
        r = self.verdict(s)
        self.assertEqual(r["verdict"], "FAIL")
        self.assertLess(r["playback"]["advancedSeconds"], 15)

    def test_rerun_replaces_only_the_rerun_videos(self):
        first = {"videos": [{"video": "a", "verdict": "FAIL"}, {"video": "b", "verdict": "INCONCLUSIVE"}]}
        rerun = {"videos": [{"video": "a", "verdict": "PASS"}]}
        merged = cr.merged_verdicts([first, rerun])
        self.assertEqual(merged, {"a": "PASS", "b": "INCONCLUSIVE"})
        self.assertEqual(cr.overall(list(merged.values())), "INCONCLUSIVE")

    def test_overall(self):
        self.assertEqual(cr.overall(["PASS", "PASS"]), "PASS")
        self.assertEqual(cr.overall(["PASS", "INCONCLUSIVE"]), "INCONCLUSIVE")
        self.assertEqual(cr.overall(["INCONCLUSIVE", "FAIL"]), "FAIL")
        self.assertEqual(cr.overall([]), "INCONCLUSIVE")

    def test_unmuted_playback_is_an_audio_problem(self):
        self.assertEqual(cr.audio_problems(playing()), [])
        loud = playing()
        loud[4]["muted"] = False
        self.assertEqual(len(cr.audio_problems(loud)), 1)
        paused = playing()
        paused[4].update(muted=False, paused=True)
        self.assertEqual(cr.audio_problems(paused), [])


class LogTests(unittest.TestCase):
    def test_parse_redacts_urls_and_ignores_other_lines(self):
        lines = [
            log_line(10.0, "VHCanary", "PROBE_READY"),
            log_line(11.0, "VHCanary", 'LISTS ["EasyList · 202610280033"]'),
            log_line(12.0, "VHEngine", "BLOCK type=image url=https://m.youtube.com/api/stats/ads?ver=2&cpn=SECRET#x"),
            log_line(13.0, "VHEngine", "List update outcome=updated reason="),
            log_line(14.0, "VHCanary", "SAMPLE " + json.dumps(sample(0, 1.0))),
            log_line(15.0, "VHCanary", "SAMPLE {broken"),
            "--------- beginning of main",
            "1.0 1 1 I OtherTag: SAMPLE {}",
        ]
        events = cr.parse_log(lines)
        kinds = [e["kind"] for e in events]
        self.assertEqual(kinds, ["probe_ready", "lists", "block", "update", "sample"])
        self.assertEqual(events[2]["url"], "m.youtube.com/api/stats/ads")
        self.assertNotIn("SECRET", json.dumps(events))

    def test_endpoint_patterns_match_case_file(self):
        cases = json.loads((cr.ROOT / "tools" / "shield" / "youtube-cases.json").read_text(encoding="utf-8"))
        # The probe matches full page URLs; every blocked case is an endpoint, no allowed case is.
        for c in cases["network"]:
            hit = any(p.search(c["url"]) for p in PATTERNS)
            if c["expect"] == "block":
                self.assertTrue(hit, c["id"])
            elif c["expect"] == "allow":
                self.assertFalse(hit, c["id"])

    def test_full_report_from_log_and_meta(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp, "run.log")
            rows = [log_line(100.0, "VHCanary", "PROBE_READY"), log_line(101.0, "VHCanary", 'LISTS ["EasyList · 202610280033"]')]
            rows += [log_line(110.0 + i, "VHCanary", "SAMPLE " + json.dumps(s)) for i, s in enumerate(playing())]
            other = dict(sample(0, 1.0), v="kJQP7kiw5Fk", ad=True)
            rows += [log_line(115.0, "VHCanary", "SAMPLE " + json.dumps(other))]
            log.write_text("\n".join(rows) + "\n", encoding="utf-8")
            meta = {"date": "2026-10-27 18:00", "build": "abc1234", "engine": "GeckoView 159.0", "label": "automated",
                    "attempts": [{"label": "run 1", "log": str(log), "videos": [
                        {"id": VID, "start": 105.0, "end": 180.0, "taps": 1},
                        {"id": "kJQP7kiw5Fk", "start": 181.0, "end": 260.0}]}]}
            report = cr.build_report(meta, PATTERNS)
            first, second = report["attempts"][0]["videos"]
            self.assertEqual(first["verdict"], "PASS")
            self.assertEqual((first["taps"], second["taps"]), (1, 0))
            # The other video's ad sample is outside its window and its ID differs from the first window.
            self.assertEqual(second["verdict"], "INCONCLUSIVE")
            self.assertEqual(report["overall"], "INCONCLUSIVE")
            row = cr.summary_row(report)
            self.assertTrue(row.startswith("| 2026-10-27 18:00 | abc1234 | GeckoView 159.0 | EasyList · 202610280033"))
            self.assertIn("| 2 | 1 | 0 | 1 | INCONCLUSIVE | automated |", row)


if __name__ == "__main__":
    unittest.main()
