"""Route controlled PDF responses through the existing loopback fixture server."""
from patch_support import apply

apply([
    ("tools/fixtures/shield_fixture_server.py", [
        ('''        third = self.server.server_port == THIRD_PORT

        if not third:
''', '''        third = self.server.server_port == THIRD_PORT

        from pdf_fixtures import response as pdf_response
        pdf = pdf_response(p, run)
        if pdf is not None:
            return self.send(*pdf)

        if not third:
'''),
    ]),
])
