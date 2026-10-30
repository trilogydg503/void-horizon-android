"""Serve the Slice 4 fixture through existing loopback port 8724."""
from patch_support import apply
apply([('tools/fixtures/context_server.py', [(
    '    if path == "/link.html":\n',
    '    if path == "/reopen.html":\n        from reopen_fixtures import page as reopen_page\n        return reopen_page(run)\n'
    '    if path == "/link.html":\n',
)])])
