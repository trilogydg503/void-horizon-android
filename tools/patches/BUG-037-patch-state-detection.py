"""BUG-037: a pending deletion (new text inside the old text) was reported as already applied."""
from patch_support import apply

apply([
    ("tools/patches/patch_support.py", [(
        '        for old, new in converted:\n'
        '            if text.count(new) == 1 and text.replace(new, "", 1).count(old) == 0:\n'
        '                local_states.append("applied")\n'
        '            elif text.count(old) == 1 and text.count(new) == 0:\n'
        '                local_states.append("pending")\n'
        '            else:\n'
        '                raise SystemExit(f"ABORT {relative}: unexpected anchor counts ({text.count(old)}, {text.count(new)})")\n',
        '        for old, new in converted:\n'
        '            # Either text may contain the other (appends, deletions); count only free occurrences.\n'
        '            applied = text.count(new) == 1 and text.count(old) == new.count(old)\n'
        '            pending = text.count(old) == 1 and text.count(new) == old.count(new)\n'
        '            if applied and not pending:\n'
        '                local_states.append("applied")\n'
        '            elif pending and not applied:\n'
        '                local_states.append("pending")\n'
        '            else:\n'
        '                raise SystemExit(f"ABORT {relative}: unexpected anchor counts ({text.count(old)}, {text.count(new)})")\n',
    )]),
])
