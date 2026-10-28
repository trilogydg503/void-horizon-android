"""BUG-074: assert the hostile-name security property, not GeckoView 158's exact string.

GeckoView 159 rewrites '/' in a Content-Disposition filename to '_' before the app sees it,
so "../../etc/passwd.txt" now arrives as "_.._etc_passwd.txt" instead of a path the app cuts
to "passwd.txt". Either way the saved name must be one safe segment: no separators, no
leading dot, no reserved characters, and it keeps the real "passwd.txt" ending.
"""
from patch_support import apply
apply([('app/src/androidTest/java/com/voidhorizon/browser/DownloadsTest.kt', [(
    '    fun hostileServerNameIsCleaned() {\n'
    '        created += "passwd.txt"\n'
    '        offer("/download/evil?run=dlevil")\n'
    '        assertEquals("passwd.txt", app.downloads().pending!!.name)\n'
    '        compose.runOnIdle { app.downloads().decline() }\n'
    '    }\n',
    '    fun hostileServerNameIsCleaned() {\n'
    '        created += "passwd.txt"\n'
    '        offer("/download/evil?run=dlevil")\n'
    '        // BUG-074: GeckoView 158 passed "../../etc/passwd.txt" (cut here to "passwd.txt");\n'
    '        // 159 already turns "/" into "_". Either way it must be one safe name segment.\n'
    '        val name = app.downloads().pending!!.name\n'
    '        assertTrue(name, name in setOf("passwd.txt", "_.._etc_passwd.txt"))\n'
    '        assertTrue(name, name.none { it in "/\\\\<>:\\"|?*" } && !name.startsWith("."))\n'
    '        compose.runOnIdle { app.downloads().decline() }\n'
    '    }\n',
)])])
