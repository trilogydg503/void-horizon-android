"""YouTube-shaped play/pause-only video session; debug-only extension registration.

The document never loads the fallback itself. Gecko must inject the shipped
MAIN-world content script from the DEBUG manifest. Normal release matches stay
YouTube-only. Reuses the quiet 60-second WAV, decoded by an HTMLVideoElement.
"""
from media_controls_fixtures import tone_long


def response(path, run, third):
    if path == "/youtube-controls.wav":
        return 200, "audio/wav", tone_long(), {}
    if path != "/youtube-controls.html":
        return None
    body = (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>ytc {run} idle</title>"
        "<style>body{margin:0;background:#05080b;color:#fff;font:16px sans-serif}"
        "#play{width:100%;height:220px;border:0;background:#0b3d2e;color:#fff;font-size:28px}"
        "video{width:100%;height:100px}</style></head><body>"
        "<button id='play'>Play video tone</button><video id='v' preload='auto' src='/youtube-controls.wav'></video>"
        "<script>"
        f"const RUN='{run}',v=document.querySelector('video'),counts={{}},ms=navigator.mediaSession;"
        "const sah=MediaSession.prototype.setActionHandler;"
        "MediaSession.prototype.setActionHandler=function(a,h){if(a!=='play'&&a!=='pause')"
        f"new Image().src='{third}/ok/ytc-report?run='+RUN+'&ev=handler-'+a+'&on='+(h!==null);"
        "return sah.call(this,a,h);};"
        "ms.metadata=new MediaMetadata({title:'YouTube controls fixture',artist:'VOID fixture'});"
        "ms.setActionHandler('play',()=>v.play());ms.setActionHandler('pause',()=>v.pause());"
        "let reportedPlaying=0;"
        "function title(){document.title='ytc '+RUN+' t='+Math.round(v.currentTime)+' '+"
        "Object.keys(counts).sort().map(k=>k+'='+counts[k]).join(' ')+' reportedPlaying='+reportedPlaying;}"
        "function rep(ev){counts[ev]=(counts[ev]||0)+1;let t=Math.round(v.currentTime);title();"
        f"const url='{third}/ok/ytc-report?run='+RUN+'&ev='+ev+'&t='+t+'&paused='+v.paused+'&n='+counts[ev];"
        "fetch(url,{credentials:'omit',cache:'no-store'}).then(r=>{if(!r.ok)throw Error('report failed');return r.text();})"
        ".then(()=>{if(ev==='playing'){reportedPlaying++;title();}}).catch(()=>{});}"
        "['playing','pause','seeked','ended'].forEach(e=>v.addEventListener(e,()=>rep(e)));"
        "document.getElementById('play').onclick=()=>v.play();"
        "</script></body></html>"
    ).encode()
    return 200, "text/html; charset=utf-8", body, {}
