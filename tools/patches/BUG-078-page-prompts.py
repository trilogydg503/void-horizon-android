"""BUG-078: page dialogs, form pickers, file upload and HTTP sign-in (GeckoView PromptDelegate).

GeckoView dismisses every prompt when a session has no PromptDelegate. Each tab now owns a
PagePrompts controller (new file) that is the session's prompt delegate; BrowserScreen shows
the selected tab's prompt in trusted dialogs (new PagePromptDialog.kt). The tab tells the
controller about page start/stop (dialog blocking, upload-copy cleanup), crash and close.
"""
from patch_support import apply

TAB = 'app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt'

apply([
    ('app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt', [
        (
            '    val captureRuntime = com.voidhorizon.browser.permissions.CaptureRuntime(context.applicationContext)\n',
            '    val captureRuntime = com.voidhorizon.browser.permissions.CaptureRuntime(context.applicationContext)\n'
            '\n'
            '    /** Application context for per-tab helpers such as page-prompt upload copies (BUG-078). */\n'
            '    val appContext: Context = context.applicationContext\n',
        ),
    ]),
    (TAB, [
        (
            '        controller.sessionIsCurrent = { requested -> open && requested === session }\n'
            '    }\n'
            '\n'
            '    /** Find in page',
            '        controller.sessionIsCurrent = { requested -> open && requested === session }\n'
            '    }\n'
            '\n'
            '    /** Page dialogs and form pickers (BUG-078); one at a time, shown only while this tab is selected. */\n'
            '    val prompts = com.voidhorizon.browser.prompts.PagePrompts(engine.appContext).also { controller ->\n'
            '        controller.sessionIsCurrent = { requested -> open && requested === session }\n'
            '        controller.committedUrl = { committedUrl }\n'
            '    }\n'
            '\n'
            '    /** Find in page',
        ),
        (
            '        permissions.invalidate()\n'
            '        find.close()\n'
            '        fullScreen = false\n'
            '        engine.removeNavigationListener(onShieldReady)\n',
            '        permissions.invalidate()\n'
            '        prompts.close()\n'
            '        find.close()\n'
            '        fullScreen = false\n'
            '        engine.removeNavigationListener(onShieldReady)\n',
        ),
        (
            '        fullScreen = false\n'
            '        permissions.navigate("")\n'
            '        find.close()\n'
            '        media.release(session)\n',
            '        fullScreen = false\n'
            '        permissions.navigate("")\n'
            '        prompts.reset()\n'
            '        find.close()\n'
            '        media.release(session)\n',
        ),
        (
            '        s.permissionDelegate = permissions\n',
            '        s.permissionDelegate = permissions\n'
            '        s.promptDelegate = prompts\n',
        ),
        (
            '                find.close() // A new document: old matches and highlights are gone.\n',
            '                find.close() // A new document: old matches and highlights are gone.\n'
            '                prompts.pageStarted()\n',
        ),
        (
            '                loading = false\n'
            '                progress = 100\n',
            '                loading = false\n'
            '                progress = 100\n'
            '                prompts.pageStopped()\n',
        ),
        (
            '                permissions.navigate("")\n'
            '                find.close()\n'
            '                notice = TabNotice.Crashed\n',
            '                permissions.navigate("")\n'
            '                prompts.reset()\n'
            '                find.close()\n'
            '                notice = TabNotice.Crashed\n',
        ),
    ]),
    ('app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt', [
        (
            '    CapturePermissionPrompt(tab)\n',
            '    CapturePermissionPrompt(tab)\n'
            '    PagePromptDialog(tab)\n',
        ),
    ]),
])
