"""Slice 5: run the address-suggestion server audit in full phone-suite runs."""
from patch_support import apply

apply([("tools/release/run_phone_suite.py", [
    ("'page_share','reopen_tabs','list_selection')", "'page_share','reopen_tabs','list_selection','address_suggestions')"),
])])
