"""A deferred HTTP warning commit must not rename the preceding normal History entry."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
    ('                if (!session.settings.usePrivateMode) history?.updateTitle(committedUrl, title)',
     '                if (!session.settings.usePrivateMode && !httpWarning) history?.updateTitle(committedUrl, title)'),
])])
