"""Signed upstream test fixtures must keep their exact bytes (no eol normalization)."""
from patch_support import apply

apply([(".gitattributes", [
    ('''*.jar binary
''', '''*.jar binary

# Mozilla-signed provenance fixtures: signatures cover the exact bytes.
tools/release/fixtures/** binary
'''),
])])
