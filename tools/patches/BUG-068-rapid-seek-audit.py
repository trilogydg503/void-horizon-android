"""Audit all repeated reversal events, permitting only duplicate base seeks."""
from patch_support import apply
apply([('tools/fixtures/verify_youtube_controls.py', [('''def main():''', '''def validate_seek_times(times):
    # Setting currentTime to its current value may coalesce with a nearby seek.
    # Normalize only positions within the existing two-second tolerance, then
    # collapse repeated 20s base positions. Every 30 -> 20 reversal is required.
    normalized = []
    for actual in times:
        targets = [target for target in (20, 30, 35) if abs(actual - target) <= 2]
        if len(targets) != 1:
            return False
        target = targets[0]
        if target == 20 and normalized and normalized[-1] == 20:
            continue
        normalized.append(target)
    return normalized == [20, 30, 20] + [30, 20] * 6 + [35]


def main():'''),
('''    expected = (20, 30, 20, 35)
    if not all(abs(actual - target) <= 2 for actual, target in zip(times[:4], expected)):
        raise SystemExit(f"FAIL: unexpected seek positions {times[:4]}")''', '''    if not validate_seek_times(times):
        raise SystemExit(f"FAIL: unexpected rapid-seek positions {times}")''')])])
