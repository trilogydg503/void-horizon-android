"""Refuse release PASS when startup or memory measurements are missing."""
from patch_support import apply
apply([('tools/release/release_acceptance.py', [
('''    return results


def run(args, runner=subprocess.run):''', '''    validate_measurements(results)
    return results


def validate_measurements(results):
    require(bool(results["cold_starts"]) and all(
        isinstance(row.get("first_frame_ms"), int) and row["first_frame_ms"] > 0 and
        isinstance(row.get("ready_ms"), int) and row["ready_ms"] > 0
        for row in results["cold_starts"]), "Missing startup/readiness measurement")
    require(results["pss_kb"]["processes"] > 0 and results["pss_kb"]["total"] > 0,
            "Missing process memory measurement")


def run(args, runner=subprocess.run):'''),
('require(summary is not None, "UID socket sampler produced no summary")', 'require(result.returncode == 0 and summary is not None, "UID socket sampler failed or produced no summary")'),
])])
