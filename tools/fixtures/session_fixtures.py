"""Session restore fixture: autoplay attempts and reports, without any external service."""


def restore_media_page(run):
    return (
        "<!doctype html><meta charset='utf-8'><meta name='viewport' content='width=device-width'>"
        f"<title>restore media {run}</title>"
        "<style>body{background:#05080b;color:white}button{width:100%;height:220px}</style>"
        "<button id='play'>Play media</button>"
        f"<audio id='a' loop autoplay src='http://127.0.0.1:8712/ok/tone.wav?run={run}'></audio>"
        f"<audio id='m' loop muted autoplay src='http://127.0.0.1:8712/ok/tone.wav?run={run}'></audio>"
        "<script>var a=document.getElementById('a'),m=document.getElementById('m');"
        f"function report(){{new Image().src='http://127.0.0.1:8712/ok/restore-report?run={run}'"
        "+'&paused='+a.paused+'&mutedPaused='+m.paused;}"
        "a.play().catch(()=>{});m.play().catch(()=>{});setInterval(report,1000);"
        "document.getElementById('play').onclick=()=>{a.play();};</script>"
    )
