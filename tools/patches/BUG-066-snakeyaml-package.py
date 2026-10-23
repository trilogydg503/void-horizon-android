"""Preserve SnakeYAML names used by package reflection during Gecko startup."""
from patch_support import apply
apply([('app/proguard-rules.pro', [('''# the release build on the phone (Phase 4).
''', '''# the release build on the phone (Phase 4).

# BUG-066: TypeDescription uses TypeDescription.class.getPackage().getName()
# during static initialization. Repackaging into the default package makes
# getPackage() null on Android, crashing Gecko's DebugConfig YAML startup.
# Preserve YAML names; unused code may still be shrunk and optimized.
-keepnames class org.yaml.snakeyaml.**
''')])])
