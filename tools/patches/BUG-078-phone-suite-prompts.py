"""BUG-078: the full phone-suite runner serves the page-prompt fixture and audits it.

prompt_server.py listens on 8723 (origins localhost:8723 and 127.0.0.1:8723). The runner
maps it like the other fixture ports (8719 stays never-listened; 8721/8722 stay release-only)
and runs verify_page_prompts.py after full runs.
"""
from patch_support import apply

apply([('tools/release/run_phone_suite.py', [
    (
        'PORTS = (*range(8711, 8719), 8720)\n',
        'PORTS = (*range(8711, 8719), 8720, 8723)\n',
    ),
    (
        "'http_exceptions','frame_probe')\n",
        "'http_exceptions','frame_probe','page_prompts')\n",
    ),
    (
        "'capture_permission_server','http_exception_server','landscape_server'):\n",
        "'capture_permission_server','http_exception_server','landscape_server','prompt_server'):\n",
    ),
])])
