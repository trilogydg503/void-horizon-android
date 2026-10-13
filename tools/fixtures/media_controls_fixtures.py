"""Media-controls fixture (first-party server, http://localhost:8711/media-controls.html).

  ?run=R&handlers=1   page declares navigator.mediaSession metadata, previoustrack /
                      nexttrack / seekto handlers and its position state
  ?run=R&handlers=0   plain <audio>, no Media Session API: whatever GeckoView offers by default

The audio is a quiet 60 s tone (/media/tone-long.wav). Each event sets the page title to
"mc R t=<seconds> <event> <event>=<count> ..." (a count per event type, so quick bursts
such as seeked + playing are not lost) and is mirrored to the third-party server's request log
(/ok/mc-report), so tests and the agent can observe it. Nothing plays until the user taps.
"""
import math

_TONE = None


def tone_long(seconds=60, rate=8000, freq=440, amplitude=600):
    """A quiet sine tone (about -35 dBFS), long enough for 10 s skips."""
    global _TONE
    if _TONE is None:
        frames = rate * seconds
        samples = b"".join(
            int(amplitude * math.sin(2 * math.pi * freq * i / rate)).to_bytes(2, "little", signed=True)
            for i in range(frames))
        header = b"RIFF" + (36 + len(samples)).to_bytes(4, "little") + b"WAVE"
        fmt = (b"fmt " + (16).to_bytes(4, "little") + (1).to_bytes(2, "little")
               + (1).to_bytes(2, "little") + rate.to_bytes(4, "little")
               + (rate * 2).to_bytes(4, "little") + (2).to_bytes(2, "little")
               + (16).to_bytes(2, "little"))
        _TONE = header + fmt + b"data" + len(samples).to_bytes(4, "little") + samples
    return _TONE


def media_controls_page(run, handlers, third):
    session = (
        "var ms=navigator.mediaSession;"
        "ms.metadata=new MediaMetadata({title:'controls '+RUN,artist:'VOID fixture'});"
        "ms.setActionHandler('previoustrack',function(){rep('previoustrack');});"
        "ms.setActionHandler('nexttrack',function(){rep('nexttrack');});"
        "ms.setActionHandler('seekto',function(d){a.currentTime=d.seekTime;rep('seekto');});"
        "function pos(){if(isFinite(a.duration))ms.setPositionState("
        "{duration:a.duration,playbackRate:a.playbackRate,position:a.currentTime});}"
        "['loadedmetadata','playing','pause','seeked','ratechange'].forEach(function(e){a.addEventListener(e,pos);});"
    ) if handlers else ""
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>mc {run} idle</title>"
        "<style>body{background:#05080b;color:#e6edf1;font:16px sans-serif;margin:0}"
        "#play{display:block;width:100%;height:220px;font-size:28px;background:#0b3d2e;color:#fff;border:0}</style>"
        "</head><body><button id='play'>Play tone</button><p id='s'>idle</p>"
        f"<audio id='a' preload='auto' src='/media/tone-long.wav?run={run}'></audio>"
        "<script>"
        f"var RUN='{run}',a=document.getElementById('a'),counts={{}};"
        # Title "mc R t=<s> <event> <event>=<count> ...": counts survive quick event bursts (seeked, playing).
        "function rep(ev){var t=Math.round(a.currentTime);counts[ev]=(counts[ev]||0)+1;"
        "document.title='mc '+RUN+' t='+t+' '+ev+' '+Object.keys(counts).sort().map(function(k){"
        "return k+'='+counts[k];}).join(' ');"
        "document.getElementById('s').textContent=document.title;"
        f"new Image().src='{third}/ok/mc-report?run='+RUN+'&ev='+ev+'&t='+t;}}"
        "['playing','pause','seeked','ended'].forEach(function(e){a.addEventListener(e,function(){rep(e);});});"
        f"{session}"
        "document.getElementById('play').onclick=function(){a.play().then(function(){rep('started');},"
        "function(e){rep('playfail-'+e.name);});};"
        "</script></body></html>"
    ).encode()


def media_controls_response(path, query, run, third):
    """(status, content type, body, headers) for /media-controls.html and /media/tone-long.wav, else None."""
    if path == "/media-controls.html":
        handlers = query.get("handlers", ["1"])[0] == "1"
        return 200, "text/html; charset=utf-8", media_controls_page(run, handlers, third), {}
    if path == "/media/tone-long.wav":
        return 200, "audio/wav", tone_long(), {}
    return None
