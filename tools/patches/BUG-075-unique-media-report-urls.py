"""BUG-075: every YouTube-controls fixture event report gets a unique URL.

Repeated seeks to the same position produced byte-identical report image URLs, which
Gecko's in-document image cache can answer without a network request, so the server log
missed some seeks (timing-dependent) and the rapid-seek audit failed although the phone
test passed. The per-event counter the page already keeps now goes into the URL.
"""
from patch_support import apply
apply([('tools/fixtures/youtube_controls_fixtures.py', [(
    "+'&ev='+ev+'&t='+t+'&paused='+v.paused;}}\"",
    "+'&ev='+ev+'&t='+t+'&paused='+v.paused+'&n='+counts[ev];}}\"",
)])])
