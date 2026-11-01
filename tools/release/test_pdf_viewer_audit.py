"""PDF evidence rejects missed/duplicate fetches, blocked arrivals and missing media ticks."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fixtures"))
from verify_pdf_viewer import DOCUMENTS, audit


def row(run, path, time=1):
    return {"t": time, "status": 200, "method": "GET", "path": path + "?run=" + run}


class PdfViewerAuditTest(unittest.TestCase):
    def complete(self):
        rows = [row(run, path) for run, path in DOCUMENTS.items()]
        rows += [row("pdf-navigation", "/pdf/start.html"), row("pdf-audio", "/media-bg.html"),
                 row("pdf-block-control", "/pdf/start.html")]
        rows += [row("pdf-audio", "/ok/media-report") | {"path": "/ok/media-report?run=pdf-audio&ev=playing&paused=false"}]
        rows += [row("pdf-audio", "/ok/media-report", t) | {"path": "/ok/media-report?run=pdf-audio&ev=tick&paused=false"} for t in (2, 4)]
        return rows

    def test_complete(self):
        self.assertEqual([], audit(self.complete()))

    def test_missing_or_refetched_pdf(self):
        rows = self.complete()
        self.assertTrue(audit(rows[1:]))
        self.assertTrue(audit(rows + [row("pdf-save", "/pdf/inline.pdf")]))

    def test_blocked_pdf_leak(self):
        self.assertTrue(audit(self.complete() + [row("pdf-blocked", "/ads/pdf-blocked.pdf")]))

    def test_media_ticks_are_required_after_the_pdf_arrives(self):
        rows = self.complete()
        self.assertTrue(audit(rows[:-1]))
        rows[-1]["t"] = 0
        self.assertTrue(audit(rows))

    def test_unexpected_scenario(self):
        self.assertTrue(audit(self.complete() + [row("pdf-stray", "/pdf/inline.pdf")]))
        self.assertTrue(audit(self.complete() + [row("pdf-save", "/pdf/extra.pdf")]))

    def test_failed_document_is_not_a_control(self):
        rows = self.complete()
        rows[0]["status"] = 500
        self.assertTrue(audit(rows))

    def test_focused_actions_have_no_probe_requirement(self):
        rows = [r for r in self.complete() if "run=pdf-probe" not in r["path"]]
        self.assertEqual([], audit(rows, focused_actions=True))


if __name__ == "__main__":
    unittest.main()
