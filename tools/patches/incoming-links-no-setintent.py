"""onNewIntent does not replace the launch intent: nothing reads getIntent() after onCreate, and
ActivityScenario identifies its activity by that intent (teardown never saw DESTROYED)."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/MainActivity.kt", [(
        '        super.onNewIntent(intent)\n'
        '        setIntent(intent)\n',
        '        super.onNewIntent(intent)\n',
    )]),
])
