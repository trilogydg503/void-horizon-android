# VOID HORIZON release shrinking rules.
# Keep this file minimal; add rules only with a documented reason and verify
# the release build on the phone (Phase 4).

# BUG-066: TypeDescription uses TypeDescription.class.getPackage().getName()
# during static initialization. Repackaging into the default package makes
# getPackage() null on Android, crashing Gecko's DebugConfig YAML startup.
# Preserve YAML names; unused code may still be shrunk and optimized.
-keepnames class org.yaml.snakeyaml.**
