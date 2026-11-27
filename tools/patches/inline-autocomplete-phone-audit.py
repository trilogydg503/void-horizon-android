"""Inline completion: the full phone run also audits the fixture server for
InlineAutocompletePhoneTest (tools/fixtures/verify_inline_autocomplete.py)."""
from patch_support import apply

apply([
    ("tools/release/run_phone_suite.py", [
        ("'list_selection','address_suggestions','bookmark_import',",
         "'list_selection','address_suggestions','inline_autocomplete','bookmark_import',"),
    ]),
])
