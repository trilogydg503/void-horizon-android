"""Slice 3: share only a committed, loaded page, through trusted browser UI."""
from patch_support import apply

apply([
    ('app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt', [(
        '    /** The last address this tab recorded in history:',
        '    /** Share the committed document only; never a pending target, error or dormant tab. */\n'
        '    val shareAddress: String? get() = committedUrl.takeIf { open && started && !loading &&\n'
        '        restoreUrl == null && pendingUrl == null && !httpWarning && notice !is TabNotice.LoadFailed &&\n'
        '        notice != TabNotice.Crashed && notice != TabNotice.PrivateHttpBlocked }\n\n'
        '    /** The last address this tab recorded in history:'
    )]),
    ('app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt', [(
        '                                FindButton(tab)\n',
        '                                FindButton(tab)\n                                PageShareButton(tab)\n'
    )]),
])
