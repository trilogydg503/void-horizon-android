"""BUG-016: background-playback fixture for the fixture server.

/media-bg.html plays a quiet looping tone (never pauses itself) and reports
playback time, paused flag and page visibility every 2 s and on media and
visibility events to /ok/media-report on the third-party server. Comparing
those reports with Home / screen-off separates "the engine or Android stopped
the media" from "the page paused itself when hidden" (YouTube does).
"""
from patch_support import apply

FIXTURE = "tools/fixtures/shield_fixture_server.py"

if __name__ == "__main__":
    apply([
        (FIXTURE, [
            ("WAV = silent_wav()\n",
             """WAV = silent_wav()


def tone_wav(seconds=6, rate=8000, freq=440, amplitude=600):
    \"\"\"A quiet sine tone (about -35 dBFS), long enough for Gecko media control.\"\"\"
    import math
    frames = rate * seconds
    samples = b"".join(
        int(amplitude * math.sin(2 * math.pi * freq * i / rate)).to_bytes(2, "little", signed=True)
        for i in range(frames))
    header = b"RIFF" + (36 + len(samples)).to_bytes(4, "little") + b"WAVE"
    fmt = (b"fmt " + (16).to_bytes(4, "little") + (1).to_bytes(2, "little")
           + (1).to_bytes(2, "little") + rate.to_bytes(4, "little")
           + (rate * 2).to_bytes(4, "little") + (2).to_bytes(2, "little")
           + (16).to_bytes(2, "little"))
    return header + fmt + b"data" + len(samples).to_bytes(4, "little") + samples


TONE = tone_wav()


def media_bg_page(run):
    \"\"\"BUG-016: user-started looping audio that reports its own state; it never pauses itself.\"\"\"
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>media {run}</title>"
        "<style>body{background:#05080b;color:#e6edf1;font:16px sans-serif;margin:0}"
        "#play{display:block;width:100%;height:220px;font-size:28px;background:#0b3d2e;color:#fff;border:0}</style>"
        "</head><body><button id='play'>Play tone</button><p id='s'>idle</p>"
        f"<audio id='a' loop preload='auto' src='{THIRD}/ok/tone.wav?run={run}'></audio>"
        "<script>"
        f"var RUN='{run}',n=0,a=document.getElementById('a');"
        "function rep(ev){n++;var q='run='+RUN+'&case=media-bg&ev='+ev+'&n='+n+'&t='+a.currentTime.toFixed(1)"
        "+'&paused='+a.paused+'&vis='+document.visibilityState;"
        f"new Image().src='{THIRD}/ok/media-report?'+q;document.getElementById('s').textContent=q;}}"
        "['play','playing','pause','waiting','suspend','stalled','ended','emptied'].forEach(function(e){"
        "a.addEventListener(e,function(){rep(e);});});"
        "document.addEventListener('visibilitychange',function(){rep('visibility');});"
        "window.addEventListener('pagehide',function(){rep('pagehide');});"
        "setInterval(function(){rep('tick');},2000);"
        "document.getElementById('play').onclick=function(){a.play().then(function(){rep('started');},"
        "function(e){rep('playfail-'+e.name);});};"
        "</script></body></html>"
    )
"""),
            ("""            if p == "/scriptlet.html":""",
             """            if p == "/media-bg.html":
                return self.send(200, "text/html; charset=utf-8", media_bg_page(run).encode())
            if p == "/scriptlet.html":"""),
            ("""        if p.endswith(".wav"):
            return self.send(200, "audio/wav", WAV)""",
             """        if p.endswith("/tone.wav"):
            return self.send(200, "audio/wav", TONE)
        if p.endswith(".wav"):
            return self.send(200, "audio/wav", WAV)"""),
        ]),
    ])
