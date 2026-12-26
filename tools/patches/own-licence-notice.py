"""Licences & notices names VOID HORIZON's own licence (GPL-3.0-or-later) and its source address, with a test."""
from patch_support import apply

apply([
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="licences_intro">''',
         '''    <string name="licences_app">VOID HORIZON is free software. You may use, share and change it under the GNU General Public License, version 3 or (at your option) any later version. It comes with no warranty.</string>
    <string name="licences_app_url" translatable="false">https://github.com/trilogydg503/void-horizon-android</string>
    <string name="licences_intro">'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/LicencesPanel.kt", [
        ('''            item {
                Text(
                    stringResource(R.string.licences_intro, notices.components.size),
''', '''            item {
                SelectionContainer {
                    Column(modifier = Modifier.fillMaxWidth().testTag("licences_app")) {
                        Text(stringResource(R.string.licences_app), style = MaterialTheme.typography.bodyMedium)
                        Text(
                            stringResource(R.string.licences_source, stringResource(R.string.licences_app_url)),
                            style = MaterialTheme.typography.bodyMedium,
                        )
                    }
                }
            }
            item {
                Text(
                    stringResource(R.string.licences_intro, notices.components.size),
'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/LicencesTest.kt", [
        ('''import androidx.compose.ui.test.hasTestTag
''', '''import androidx.compose.ui.test.hasTestTag
import androidx.compose.ui.test.hasText
'''),
        ('''import androidx.compose.ui.test.onAllNodesWithText
''', '''import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
'''),
        ('''        snapshot("vh-licences.png")
''', '''        // The app's own licence comes first, with the address of its source.
        compose.onNodeWithTag("licences_app").assertIsDisplayed()
        compose.onNodeWithText("GNU General Public License, version 3 or", substring = true).assertIsDisplayed()
        compose.onNode(hasText("https://github.com/trilogydg503/void-horizon-android", substring = true)).assertIsDisplayed()
        snapshot("vh-licences.png")
'''),
    ]),
])
