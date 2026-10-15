"""Exact-anchor, all-target preflight for project patch scripts."""
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def apply(patches):
    plans = []
    states = []
    for relative, hunks in patches:
        path = ROOT / relative
        original = path.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in original else "\n"
        text = original
        local_states = []
        converted = [(old.replace("\n", nl), new.replace("\n", nl)) for old, new in hunks]
        for old, new in converted:
            # Either text may contain the other (appends, deletions); count only free occurrences.
            applied = text.count(new) == 1 and text.count(old) == new.count(old)
            pending = text.count(old) == 1 and text.count(new) == old.count(new)
            if applied and not pending:
                local_states.append("applied")
            elif pending and not applied:
                local_states.append("pending")
            else:
                raise SystemExit(f"ABORT {relative}: unexpected anchor counts ({text.count(old)}, {text.count(new)})")
        states.extend(local_states)
        if all(s == "pending" for s in local_states):
            for old, new in converted:
                text = text.replace(old, new, 1)
        for old, new in converted:
            if text.count(new) != 1 or text.replace(new, "", 1).count(old) != 0:
                raise SystemExit(f"ABORT {relative}: after-state validation failed")
        plans.append((path, text))
    if len(set(states)) != 1:
        raise SystemExit("ABORT: mixed applied/pending states; nothing written")
    if states[0] == "applied":
        print("Already applied; all targets verified, no writes")
        return
    # Stage every file before replacement. os.replace is atomic per file only.
    staged = []
    try:
        for path, text in plans:
            fd, temp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
            staged.append((path, temp))
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as output:
                output.write(text)
        for path, temp in staged:
            os.replace(temp, path)
            print(f"Patched {path.relative_to(ROOT)}")
    except OSError as error:
        raise SystemExit(f"WRITE FAILED (some replacements may have completed): {error}")
    finally:
        for _, temp in staged:
            if os.path.exists(temp):
                os.remove(temp)
