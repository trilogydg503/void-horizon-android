"""Slice 10b follow-up: a wider margin for the "response stays held" audit.

/download/held.bin was 8 MiB over ~19 s. While the picker waits, GeckoView keeps the channel
suspended, and only the kernel/adb socket buffers fill: 6.1 MB in one run and 7.3 MB in the
next. That is too close to 8 MiB for a reliable audit. The fixture now sends 16 MiB at twice
the pace (still ~19 s), so an unbounded stream would deliver all 16 MiB within the 25 s wait.
"""
from patch_support import apply

SERVER = "tools/fixtures/shield_fixture_server.py"

apply([
    (SERVER, [
        ('''        """Slice 10b: 8 MiB of a known pattern, paced (~19 s), then logs how the transfer ended.''',
         '''        """Slice 10b: 16 MiB of a known pattern, paced (~19 s), then logs how the transfer ended.'''),
        ("""        size = 8 * 1024 * 1024
        self.record(200)""", """        size = 16 * 1024 * 1024
        self.record(200)"""),
        ("""                sent += min(len(chunk), size - sent)
                time.sleep(0.15)""", """                sent += min(len(chunk), size - sent)
                time.sleep(0.075)"""),
    ]),
])
