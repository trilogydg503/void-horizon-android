"""Require server evidence for page-display controls in the complete phone gate."""
from patch_support import apply

apply([("tools/release/run_phone_suite.py", [
    ("'save_as','pdf_viewer')", "'save_as','pdf_viewer','page_display')"),
])])
