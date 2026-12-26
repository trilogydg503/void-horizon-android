"""BUG-124: the date picker's last week can be reached when the phone is sideways.

DatePickerDialog limits its height to the window; the calendar inside did not scroll, so in a short
window its last rows were pushed under the buttons. The calendar area now scrolls.
"""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/ui/PagePromptDialog.kt", [
        ('''            Column(Modifier.testTag("prompt_date")) {
''', '''            // BUG-124: a sideways window is too short for a whole month; the buttons stay in place.
            Column(Modifier.testTag("prompt_date").verticalScroll(rememberScrollState())) {
'''),
    ]),
])
