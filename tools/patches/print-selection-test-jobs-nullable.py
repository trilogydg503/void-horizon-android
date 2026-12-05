"""Follow-up to print-selection-test-jobs.py: PrintJob.getId() is a nullable platform type in Kotlin."""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/PrintSelectionTest.kt", [
        ('''        earlierJobs = jobs().map { it.id }.toSet()
''', '''        earlierJobs = jobs().mapNotNull { it.id }.toSet()
'''),
    ]),
])
