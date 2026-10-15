"""Give the trusted error document the page space; avoid duplicating its long warning in chrome."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
    ('                        tab.notice?.let { NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload, onOpenShared = tab::submit) }',
     '                        if (!tab.httpWarning) {\n                            tab.notice?.let { NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload, onOpenShared = tab::submit) }\n                        }'),
])])
