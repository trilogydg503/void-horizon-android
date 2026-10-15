"""ContentPermission.uri is annotated non-null in GeckoView 158; drop the dead elvis (compiler warning)."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/permissions/CapturePermissions.kt", [(
        '        val uri: String = perm.uri ?: ""\n',
        '        val uri: String = perm.uri\n',
    )]),
])
