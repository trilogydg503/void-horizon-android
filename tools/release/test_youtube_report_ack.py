"""BUG-094: playback state cannot acknowledge a report still in flight or refused."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/fixtures"))
from youtube_controls_fixtures import response


class YouTubeReportAckTest(unittest.TestCase):
    def check_response(self, success):
        html = response("/youtube-controls.html", "ytc-ack", "http://127.0.0.1:8712")[2].decode()
        result = subprocess.run(
            ["node", str(Path(__file__).with_name("check_youtube_report_ack.mjs"))],
            input=json.dumps({"html": html, "success": success}), text=True,
            capture_output=True, check=False,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_delayed_success_waits_for_the_body(self):
        self.check_response(True)

    def test_failed_response_never_claims_playing_evidence(self):
        self.check_response(False)


if __name__ == "__main__":
    unittest.main()
