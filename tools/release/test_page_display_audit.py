import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fixtures"))
from verify_page_display import audit, DOCUMENTS


def evidence():
    rows = []
    def row(path):
        rows.append({"path": path, "status": 200, "method": "GET", "t": len(rows)})
    for run, count in DOCUMENTS.items():
        for _ in range(count):
            row(f"/display/page.html?run={run}")
        for height, scale in ({"display-text": [(20, 1), (30, 1)], "display-normal": [(40, 1)],
                               "display-private": [(40, 1)], "display-zoom": [(20, 1), (20, 2), (20, 1)]}[run]):
            row(f"/ok/page-display-report?run={run}&h={height}&scale={scale}&value=keep+this+form")
    row("/media-bg.html?run=display-audio")
    for event in ("playing", "tick", "tick"):
        row(f"/ok/media-report?run=display-audio&ev={event}&paused=false")
    return rows


class PageDisplayAuditTest(unittest.TestCase):
    def test_complete(self):
        self.assertEqual([], audit(evidence()))
    def test_extra_navigation_is_refused(self):
        rows = evidence(); rows.append(dict(rows[0])); self.assertTrue(audit(rows))
    def test_unscaled_private_text_is_refused(self):
        rows = evidence()
        for row in rows:
            if "report?run=display-private" in row["path"]:
                row["path"] = row["path"].replace("h=40", "h=20")
        self.assertTrue(audit(rows))
    def test_zoom_must_change_and_reset(self):
        rows = evidence()
        for row in rows:
            row["path"] = row["path"].replace("scale=2", "scale=1")
        self.assertTrue(audit(rows))
    def test_media_ticks_are_required(self):
        self.assertTrue(audit([r for r in evidence() if "ev=tick" not in r["path"]]))
    def test_failed_or_malformed_report_is_refused(self):
        rows = evidence(); rows[0]["status"] = 500; self.assertTrue(audit(rows))
        rows = evidence()
        rows[2]["path"] = rows[2]["path"].replace("h=20", "h=NaN")
        self.assertTrue(audit(rows))
