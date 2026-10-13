"""BUG-017: fullscreen fixture for the fixture server.

/fullscreen.html requests fullscreen for a block on tap (a user gesture) and
reports, in its title and to /ok/fs-report, whether it is fullscreen and how
much of the screen the page actually gets: h/w = window.inner{Height,Width} as
a percentage of screen.{height,width}. Real fullscreen is ~100%.
"""
from patch_support import apply

FIXTURE = "tools/fixtures/shield_fixture_server.py"

if __name__ == "__main__":
    apply([
        (FIXTURE, [
            ("TONE = tone_wav()\n",
             """TONE = tone_wav()


def fullscreen_page(run):
    \"\"\"BUG-017: tap to enter fullscreen; title reports coverage of the screen.\"\"\"
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>fs {run}: idle</title>"
        "<style>body{margin:0;background:#05080b;color:#e6edf1;font:16px sans-serif}"
        "#stage{height:240px;display:flex;align-items:center;justify-content:center;"
        "background:#0b3d2e;font-size:28px}#stage:fullscreen{width:100vw;height:100vh}</style>"
        "</head><body><div id='stage'>Tap for fullscreen</div><script>"
        f"var RUN='{run}',s=document.getElementById('stage');"
        "function report(){var fs=document.fullscreenElement?'on':'off';"
        "var h=Math.round(100*window.innerHeight/screen.height),w=Math.round(100*window.innerWidth/screen.width);"
        "document.title='fs '+RUN+': '+fs+' h='+h+' w='+w;"
        f"new Image().src='{THIRD}/ok/fs-report?run='+RUN+'&case=fullscreen&state='+encodeURIComponent(document.title);}}"
        "s.onclick=function(){if(!document.fullscreenElement){s.requestFullscreen().catch(function(e){"
        "document.title='fs '+RUN+': fail '+e.name;});}};"
        "document.addEventListener('fullscreenchange',function(){setTimeout(report,800);});"
        "window.addEventListener('resize',function(){setTimeout(report,300);});"
        "report();</script></body></html>"
    )
"""),
            ("""            if p == "/media-bg.html":""",
             """            if p == "/fullscreen.html":
                return self.send(200, "text/html; charset=utf-8", fullscreen_page(run).encode())
            if p == "/media-bg.html":"""),
        ]),
    ])
