"""Android shortens same-package Activity names in Fully drawn logs."""
from patch_support import apply
apply([('tools/release/release_acceptance.py', [('''    lines = [l for l in logcat.splitlines() if f"Fully drawn {package}/{ACTIVITY}" in l]''', '''    components = [f"{package}/{ACTIVITY}"]
    if ACTIVITY.startswith(package + "."):
        components.append(package + "/" + ACTIVITY[len(package):])
    lines = [l for l in logcat.splitlines() if any(f"Fully drawn {c}:" in l for c in components)]''')])])
