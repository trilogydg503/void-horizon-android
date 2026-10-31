"""Slice 10a: full phone runs also audit ImageActionsTest (26th audit, context_server.py log)."""
from patch_support import apply

apply([
    ("tools/release/run_phone_suite.py", [
        ("'third_party_cookies','request_inspector')", "'third_party_cookies','request_inspector','image_actions')"),
    ]),
])
