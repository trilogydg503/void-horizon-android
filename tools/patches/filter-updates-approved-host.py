"""Owner approval 2026-10-14: easylist.to (EasyList/EasyPrivacy updates) is an
approved self-initiated host. Add it to the socket checker's default list."""
from patch_support import apply

apply([("tools/spike/Watch-UidSockets.ps1", [
    ('        "content-signature-2.cdn.mozilla.net"\n    )\n',
     '        "content-signature-2.cdn.mozilla.net",\n'
     '        # Horizon Shield list updates (owner-approved 2026-10-14).\n'
     '        "easylist.to"\n    )\n'),
])])
