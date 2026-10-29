"""Owner decision 2026-10-29: no Android text actions (Ask Gemini etc.) in private tabs.

GeckoView's own selection toolbar (BasicSelectionActionDelegate, installed by the GeckoView
when a session is shown) lists other apps' ACTION_PROCESS_TEXT activities, such as
"Ask Gemini". Tapping one sends the selected text to that app. Private tabs now switch those
external actions off whenever they are shown. Copy, Cut, Paste and Select all stay. Normal
tabs keep them on. The same view is reused for every tab, so the switch is set on each update.
"""
from patch_support import apply

apply([
    ('app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt', [
        (
            '        update = { view -> if (view.session !== tab.session) view.setSession(tab.session) },\n',
            '        update = { view ->\n'
            '            if (view.session !== tab.session) view.setSession(tab.session)\n'
            '            // Owner decision 2026-10-29: other apps\' text actions (Ask Gemini …) only in normal tabs;\n'
            '            // private tabs keep Copy, Cut, Paste and Select all.\n'
            '            (tab.session.selectionActionDelegate as? org.mozilla.geckoview.BasicSelectionActionDelegate)\n'
            '                ?.enableExternalActions(!tab.isPrivate)\n'
            '        },\n',
        ),
    ]),
    ('app/src/androidTest/java/com/voidhorizon/browser/PageContextMenuTest.kt', [
        (
            '    @Test fun theMenuClosesOnTabSwitch() {\n',
            '    /** Owner decision 2026-10-29: private tabs offer no other apps\' text actions (Ask Gemini …). */\n'
            '    @Test fun privateTabsOfferNoAndroidTextActionsAndNormalTabsKeepThem() {\n'
            '        fun external(tab: BrowserTab) = compose.runOnIdle {\n'
            '            (tab.session.selectionActionDelegate as org.mozilla.geckoview.BasicSelectionActionDelegate).areExternalActionsEnabled()\n'
            '        }\n'
            '        val privateTab = open("text.html?run=cm-text-private", privateMode = true)\n'
            '        touch()\n'
            '        assertFalse("Private tab: no external text actions", external(privateTab))\n'
            '        val normal = open("text.html?run=cm-text-normal")\n'
            '        touch()\n'
            '        assertTrue("Normal tab keeps them", external(normal))\n'
            '        compose.runOnIdle { app.tabs().select(privateTab) }\n'
            '        compose.waitForIdle()\n'
            '        assertFalse("Back on the private tab, the same view switches them off again", external(privateTab))\n'
            '        assertTrue(noMenu())\n'
            '    }\n'
            '\n'
            '    @Test fun theMenuClosesOnTabSwitch() {\n',
        ),
    ]),
])
