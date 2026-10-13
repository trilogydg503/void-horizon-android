"""BUG-027 follow-up: clear focus with the bottom sheet's own focus manager.

ModalBottomSheet content lives in its own window with its own focus owner. The first
fix took LocalFocusManager outside the sheet, so clearFocus() cleared the activity's
focus and the search field kept the keyboard (phone: HistoryTest keyboard check
failed in 3 of 3 full runs, keyboard still up 5 s after Cancel). Read it inside the
sheet content instead.
"""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/ui/HistoryPanel.kt", [
    ("    var confirmClear by remember { mutableStateOf(false) }\n"
     "    val focus = LocalFocusManager.current\n"
     "    if (confirmClear) {\n",
     "    var confirmClear by remember { mutableStateOf(false) }\n"
     "    if (confirmClear) {\n"),
    ("    ModalBottomSheet(onDismissRequest = dismiss, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {\n",
     "    ModalBottomSheet(onDismissRequest = dismiss, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {\n"
     "        // The sheet has its own window and focus owner: the search field's focus lives here.\n"
     "        val focus = LocalFocusManager.current\n"),
])])
