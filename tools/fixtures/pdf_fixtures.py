"""Inert native PDF viewer and explicit attachment controls; no external resource."""
from pathlib import Path

PDF = Path(__file__).with_name("data") / "native-viewer.pdf"


def response(path, run):
    if path in ("/pdf/inline.pdf", "/pdf/attachment.pdf", "/ok/pdf-inline.pdf", "/ads/pdf-blocked.pdf"):
        disposition = "attachment" if path == "/pdf/attachment.pdf" else "inline"
        return 200, "application/pdf", PDF.read_bytes(), {
            "Content-Disposition": f'{disposition}; filename="native-viewer.pdf"',
            "X-Content-Type-Options": "nosniff",
        }
    if path == "/pdf/start.html":
        return 200, "text/html; charset=utf-8", (
            f"<!doctype html><title>PDF start {run}</title>"
            f"<a href='/pdf/inline.pdf?run={run}'>Open PDF</a>"
        ).encode(), {}
    return None
