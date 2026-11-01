"""Keep new PDF UI text in Android string resources."""
from patch_support import apply

apply([
    ("app/src/main/res/values/strings.xml", [
        ('</resources>\n', '''    <string name="pdf_shield_status">Horizon Shield is ready · PDF viewer (contents not inspected)</string>
    <string name="pdf_document_note">PDF document · Download below saves a copy after confirmation. Horizon Shield can filter the PDF request; document contents are not inspected.</string>
</resources>
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/PdfDocumentNotice.kt", [
        ('import androidx.compose.ui.unit.dp\n', 'import androidx.compose.ui.unit.dp\nimport androidx.compose.ui.res.stringResource\nimport com.voidhorizon.browser.R\n'),
        ('        "PDF document · Download below saves a copy after confirmation. " +\n'
         '            "Horizon Shield can filter the PDF request; document contents are not inspected.",\n',
         '        stringResource(R.string.pdf_document_note),\n'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('            tab.pdf.showing -> "Horizon Shield is ready · PDF viewer (contents not inspected)"\n',
         '            tab.pdf.showing -> stringResource(R.string.pdf_shield_status)\n'),
    ]),
])
