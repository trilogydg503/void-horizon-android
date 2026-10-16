"""Phase 4 preflight: offline "Licences & notices" entry on the New Tab page.

The panel itself (ui/LicencesPanel.kt, notices/Notices.kt) and its assets are new files;
this script only wires the button into NewTabPanel and adds the strings.
"""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [(
        "        Text(\n"
        "            text = stringResource(R.string.version_label, versionName),\n"
        "            modifier = Modifier.testTag(\"newtab_version\"),\n"
        "            style = MaterialTheme.typography.bodySmall,\n"
        "            color = MaterialTheme.colorScheme.onSurfaceVariant,\n"
        "        )\n"
        "    }\n"
        "}\n",
        "        Text(\n"
        "            text = stringResource(R.string.version_label, versionName),\n"
        "            modifier = Modifier.testTag(\"newtab_version\"),\n"
        "            style = MaterialTheme.typography.bodySmall,\n"
        "            color = MaterialTheme.colorScheme.onSurfaceVariant,\n"
        "        )\n"
        "        var licences by remember { mutableStateOf(false) }\n"
        "        if (licences) LicencesPanel { licences = false }\n"
        "        TextButton(onClick = { licences = true }, modifier = Modifier.testTag(\"licences_open\")) {\n"
        "            Text(stringResource(R.string.licences_open))\n"
        "        }\n"
        "    }\n"
        "}\n",
    )]),
    ("app/src/main/res/values/strings.xml", [(
        "    <string name=\"search_disclosure\">",
        "    <string name=\"licences_open\">Licences &amp; notices</string>\n"
        "    <string name=\"licences_title\">Licences and notices</string>\n"
        "    <string name=\"licences_intro\">Third-party components in VOID HORIZON: %1$d. Each is listed by licence with its version and source. The licence texts are stored in the app; nothing here is loaded from the network.</string>\n"
        "    <string name=\"licences_show_text\">Licence text</string>\n"
        "    <string name=\"licences_terms_at\">Terms: %1$s (not included in the app)</string>\n"
        "    <string name=\"licences_source\">Source: %1$s</string>\n"
        "    <string name=\"licences_close\">Close</string>\n"
        "    <string name=\"search_disclosure\">",
    )]),
])
