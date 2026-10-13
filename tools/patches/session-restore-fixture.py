"""Add bounded autoplay fixture to the existing loopback servers."""
from patch_support import apply

apply([("tools/fixtures/shield_fixture_server.py", [
    ("from urllib.parse import parse_qs, urlsplit", "from urllib.parse import parse_qs, urlsplit\nfrom session_fixtures import restore_media_page"),
    ('            if p == "/media-bg.html":', '            if p == "/restore-media.html":\n                return self.send(200, "text/html; charset=utf-8", restore_media_page(run).encode())\n            if p == "/media-bg.html":'),
])])
