"""Tab-limit notice without a count noun (lint PluralsCandidate)."""
from patch_support import apply

apply([
    ("app/src/main/res/values/strings.xml", [(
        '    <string name="notice_tab_limit">Another app asked to open a link, but all %1$d tabs are in use. Close a tab and try again.</string>\n',
        '    <string name="notice_tab_limit">Another app asked to open a link, but no more tabs can be opened (limit: %1$d). Close a tab and try again.</string>\n',
    )]),
])
