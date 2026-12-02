"""BUG-115 phone fixtures: pop-up cases to another scheme (intent:) and to .onion/.i2p. The app refuses them
(a notice on the opener); in a private tab Gecko gets a hidden throwaway window instead."""
from patch_support import apply

apply([
    ("tools/fixtures/popup_fixtures.py", [
        ('''- ok:       window.open(/popup-ok.html)                       allowed: a tab with that page
''', '''- ok:       window.open(/popup-ok.html)                       allowed: a tab with that page
- intent, onion, i2p: window.open to an app link or a separate network (BUG-115): refused with a notice;
  a private tab gets a hidden throwaway window, so window.open returns a window there
'''),
        ('''        "ok": f"report(window.open('{AD}/popup-ok.html?run={run}','_blank'))",
''', '''        "ok": f"report(window.open('{AD}/popup-ok.html?run={run}','_blank'))",
        "intent": "report(window.open('intent://example.com/#Intent;scheme=https;package=com.example.none;end','_blank'))",
        "onion": f"report(window.open('http://vhfixture{run.lower()}.onion/x','_blank'))",
        "i2p": f"report(window.open('http://vhfixture{run.lower()}.i2p/x','_blank'))",
'''),
        ('''opener_page(run, case if case.isalpha() else "")''', '''opener_page(run, case if case.isalnum() else "")'''),
        ('''- blank:    window.open('') then location = /popup-ad/blank   tab opens, its navigation is refused, tab closes
''', '''- blank:    window.open('') then location = /popup-ad/blank   tab opens, its navigation is refused, tab closes
            (before BUG-114 was fixed, window.open('') itself was refused)
'''),
    ]),
    ("tools/release/run_phone_suite.py", [
        (''''page_display','popup_rules')''', ''''page_display','popup_rules','private_refusals')'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/PopupRulesTest.kt", [
        ('''        // window.open('') is refused by the app's navigation policy before Shield is asked (an empty
        // address has no scheme; BUG-114). Either way the ad it would load never reaches the server.
        open(opener, "blank", "popblank")
        awaitTitle(opener, "popup popblank null")
        staysOneTab(opener, 2_000)''',
         '''        // window.open('') opens a blank tab (BUG-114); the ad it is sent to is refused inside it and
        // Shield closes the tab.
        open(opener, "blank", "popblank")
        awaitTitle(opener, "popup popblank opened")
        compose.waitUntil(timeoutMillis = 10_000) { compose.runOnIdle { tabs.tabs.size } == 1 }
        staysOneTab(opener, 2_000)'''),
    ]),
])
