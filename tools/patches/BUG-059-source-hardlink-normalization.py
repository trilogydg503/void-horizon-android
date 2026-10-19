"""BUG-059: normalize hard-link targets before archive-root containment checks."""
from patch_support import apply

apply([("tools/release/acquire_npm_sources.py", [
    ('resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), target)) if member.issym() else target',
     'resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), target) if member.issym() else target)'),
])])
