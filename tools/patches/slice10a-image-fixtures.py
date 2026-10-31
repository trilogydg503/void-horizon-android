"""Slice 10a fixtures: Download image / Copy image targets on context_server.py (port 8724),
on both origins: images of each kind, a sign-in refusal, an oversized picture, redirects
(one hop, a redirect loop) and /beacon.js, which the debug engine blocks as a third-party
image (EasyPrivacy) and which must therefore never arrive."""
from patch_support import apply

apply([
    ("tools/fixtures/context_server.py", [
        ('''_lock = threading.Lock()
''', '''_lock = threading.Lock()

# Slice 10a: a JPEG header is all Copy image's sniffing needs; SVG is never copyable.
JPEG = bytes([0xFF, 0xD8, 0xFF, 0xE0]) + b"\\x00\\x10JFIF\\x00" + b"\\x00" * 24 + bytes([0xFF, 0xD9])
SVG = b"<svg xmlns='http://www.w3.org/2000/svg' width='8' height='8'><rect width='8' height='8'/></svg>"
'''),
        ('''        if p == "/img.png" and self.first_party():
''', '''        if p.startswith("/pic/") or p == "/beacon.js":
            return self.picture(p, query)
        if p == "/img.png" and self.first_party():
'''),
        ('''    def do_HEAD(self):
''', '''    def picture(self, p, query):
        """Slice 10a image-fetch targets (both origins). The log shows cookie/Referer per arrival."""
        if p in ("/pic/ok.png", "/beacon.js"):
            return self.send(200, "image/png", png())
        if p == "/pic/photo":
            return self.send(200, "image/jpeg", JPEG)
        if p == "/pic/drawing.svg":
            return self.send(200, "image/svg+xml", SVG)
        if p == "/pic/big.png":
            return self.send(200, "image/png", png() + b"\\x00" * (11 * 1024 * 1024))
        if p == "/pic/signin.png":
            return self.send(401, "text/plain", b"sign in first")
        if p == "/pic/loop":
            return self.send(302, "text/plain", b"", {"Location": self.path})
        if p == "/pic/redirect":
            to = query.get("to", [""])[0]
            if not (to.startswith("/") or to.startswith(FIRST + "/") or to.startswith(SECOND + "/")):
                return self.send(400, "text/plain", b"fixture targets only")
            return self.send(302, "text/plain", b"", {"Location": to})
        return self.send(404, "text/plain", b"not found")

    def do_HEAD(self):
'''),
    ]),
])
