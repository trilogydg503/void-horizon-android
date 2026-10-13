"""Log only synthetic private-fixture cookie values at the server boundary."""
from patch_support import apply

apply([("tools/fixtures/shield_fixture_server.py", [
    ('''            "service_worker": self.headers.get("Service-Worker", ""),
        }''', '''            "service_worker": self.headers.get("Service-Worker", ""),
        }
        if urlsplit(self.path).path == "/private/storage.html":
            # Capture only this fixture's synthetic key, never arbitrary Cookie headers.
            query = parse_qs(urlsplit(self.path).query)
            key = "vh-private-" + "".join(c for c in query.get("key", [""])[0] if c.isalnum())[:40]
            values = dict(part.strip().split("=", 1) for part in self.headers.get("Cookie", "").split(";") if "=" in part)
            value = values.get(key, "empty")
            entry["private_cookie"] = value if value in {"empty", "normal", "secret", "shared"} else "unexpected"'''),
])])
