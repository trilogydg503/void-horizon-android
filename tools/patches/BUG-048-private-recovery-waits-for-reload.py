"""BUG-048: the private recovery test waits for the recovery reload; the audit expects it in a new context."""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/PrivateTabsTest.kt", [
        ('        compose.waitUntil(20_000) { private.session !== old && !private.loading }',
         '        // BUG-048: recovery reloads in a new session; wait until that page has committed there\n'
         '        // (a fresh Shield binding), not just for !loading before the reload starts.\n'
         '        compose.waitUntil(20_000) {\n'
         '            private.session !== old && !private.loading &&\n'
         '                private.protection.state?.url?.contains("run=${run}recover") == true\n'
         '        }'),
    ]),
    ("tools/fixtures/verify_private_tabs.py", [
        ('        ok = len(documents) == 1 and len(reports) == 1 and not leaks and allowed\n',
         '        # BUG-048: recovery reloads once in a replacement session; the page may not report again.\n'
         '        recover = run.endswith("recover")\n'
         '        if recover:\n'
         '            ok = len(documents) == 2 and 1 <= len(reports) <= 2 and not leaks and allowed\n'
         '            # The first load set the private cookie; the reload must arrive without it (new context).\n'
         '            ok &= documents[1][1].get("private_cookie") == "empty"\n'
         '        else:\n'
         '            ok = len(documents) == 1 and len(reports) == 1 and not leaks and allowed\n'),
        ('        for suffix in ("normal", "first", "fresh", "kept", "second", "remaining", "remainingpopup", "unsaved"):',
         '        for suffix in ("normal", "first", "fresh", "kept", "second", "remaining", "remainingpopup", "unsaved", "recover"):'),
        ('    required = {"fresh"} if args.death else {"normal", "first", "fresh", "kept", "second", "remaining", "remainingpopup", "unsaved"}',
         '    required = {"fresh"} if args.death else {"normal", "first", "fresh", "kept", "second", "remaining", "remainingpopup", "unsaved", "recover"}'),
    ]),
])
