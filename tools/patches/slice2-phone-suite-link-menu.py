"""Slice 2: the full phone-suite runner serves the long-press fixture and audits it.

context_server.py listens on 8724 (origins localhost:8724 and 127.0.0.1:8724). The runner
maps it like the other fixture ports (8719 stays never-listened; 8721/8722 stay release-only)
and runs verify_link_menu.py after full runs.
"""
from patch_support import apply

apply([('tools/release/run_phone_suite.py', [
    (
        'PORTS = (*range(8711, 8719), 8720, 8723)\n',
        'PORTS = (*range(8711, 8719), 8720, 8723, 8724)\n',
    ),
    (
        "'http_exceptions','frame_probe','page_prompts')\n",
        "'http_exceptions','frame_probe','page_prompts','link_menu')\n",
    ),
    (
        "'http_exception_server','landscape_server','prompt_server'):\n",
        "'http_exception_server','landscape_server','prompt_server','context_server'):\n",
    ),
])])
