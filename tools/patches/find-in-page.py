"""Find in page: per-tab FindInPage state, find bar, closes on navigation/tab switch/close/crash; fixture page."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [(
        '        controller.sessionIsCurrent = { requested -> open && requested === session }\n'
        '    }\n',
        '        controller.sessionIsCurrent = { requested -> open && requested === session }\n'
        '    }\n'
        '\n'
        '    /** Find in page; closes (and clears highlights) on navigation, tab switch, close and crash. */\n'
        '    val find = FindInPage { session.takeIf { open } }\n',
    ), (
        '        permissions.invalidate()\n'
        '        fullScreen = false\n'
        '        engine.removeNavigationListener(onShieldReady)\n',
        '        permissions.invalidate()\n'
        '        find.close()\n'
        '        fullScreen = false\n'
        '        engine.removeNavigationListener(onShieldReady)\n',
    ), (
        '        fullScreen = false\n'
        '        permissions.navigate("")\n'
        '        media.release(session)\n',
        '        fullScreen = false\n'
        '        permissions.navigate("")\n'
        '        find.close()\n'
        '        media.release(session)\n',
    ), (
        '                fullScreen = false\n'
        '                permissions.navigate("")\n'
        '                notice = TabNotice.Crashed\n',
        '                fullScreen = false\n'
        '                permissions.navigate("")\n'
        '                find.close()\n'
        '                notice = TabNotice.Crashed\n',
    ), (
        '                permissions.navigate("") // No consent for an uncommitted target or a previous document.\n',
        '                permissions.navigate("") // No consent for an uncommitted target or a previous document.\n'
        '                find.close() // A new document: old matches and highlights are gone.\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt", [(
        '        tabs += tab\n'
        '        selected.permissions.invalidate()\n',
        '        tabs += tab\n'
        '        selected.permissions.invalidate()\n'
        '        selected.find.close()\n',
    ), (
        '            if (selected !== tab) selected.permissions.invalidate()\n',
        '            if (selected !== tab) {\n'
        '                selected.permissions.invalidate()\n'
        '                selected.find.close()\n'
        '            }\n',
    ), (
        '        tabs.add(tabs.indexOf(opener) + 1, tab)\n'
        '        selected.permissions.invalidate()\n',
        '        tabs.add(tabs.indexOf(opener) + 1, tab)\n'
        '        selected.permissions.invalidate()\n'
        '        selected.find.close()\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [(
        '    BackHandler(enabled = !tab.canGoBack && tab.opener != null) { tabs.close(tab) }\n',
        '    BackHandler(enabled = !tab.canGoBack && tab.opener != null) { tabs.close(tab) }\n'
        '    // Back closes the find bar before it leaves the page.\n'
        '    BackHandler(enabled = tab.find.open) { tab.find.close() }\n',
    ), (
        '                SitePermissionsButton(tab)\n',
        '                Row(verticalAlignment = Alignment.CenterVertically) {\n'
        '                    SitePermissionsButton(tab)\n'
        '                    FindButton(tab)\n'
        '                }\n'
        '                if (tab.find.open) FindBar(tab.find)\n',
    )]),
    ("app/src/main/res/values/strings.xml", [(
        '    <string name="notice_dismiss">Dismiss</string>\n',
        '    <string name="notice_dismiss">Dismiss</string>\n'
        '    <string name="find_open">Find</string>\n'
        '    <string name="find_hint">Find in page</string>\n'
        '    <string name="find_count">%1$d of %2$d</string>\n'
        '    <string name="find_none">No matches</string>\n'
        '    <string name="cd_find_previous">Previous match</string>\n'
        '    <string name="cd_find_next">Next match</string>\n'
        '    <string name="cd_find_match_case">Match case</string>\n'
        '    <string name="cd_find_close">Close find</string>\n',
    )]),
    ("tools/fixtures/shield_fixture_server.py", [(
        '            if p == "/newtab.html":\n',
        '            from find_fixtures import response as find_response\n'
        '            found = find_response(p, run, THIRD)\n'
        '            if found is not None:\n'
        '                return self.send(*found)\n'
        '            if p == "/newtab.html":\n',
    ), (
        '        if p == "/ok/frame.html":\n',
        '        from find_fixtures import third_party_response as find_third_party\n'
        '        found = find_third_party(p)\n'
        '        if found is not None:\n'
        '            return self.send(*found)\n'
        '        if p == "/ok/frame.html":\n',
    )]),
])
