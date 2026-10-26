"""BUG-035: full phone runs also audit the frame page-stop probe at the fixture server.

verify_frame_probe.py requires every probe cold-fixture load to reach the server completely,
including the cross-site frame's own image (the historical BUG-035 signature was its absence).
"""
from patch_support import apply

apply([('tools/release/run_phone_suite.py', [
    ("""'download_manager','accessibility','http_exceptions')""",
     """'download_manager','accessibility','http_exceptions','frame_probe')"""),
])])
