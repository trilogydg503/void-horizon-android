"""Slice 4 document: attempts autoplay, then permits a deliberate Play and edits a form."""
import json


def page(run):
    return ("<!doctype html><meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>reopen ready</title><style>body{margin:0;background:#05080b;color:white}"
            "button{border:0;margin:0;padding:0;width:100%;height:160px;background:rgb(11,61,46);color:white;font:24px sans-serif}</style>"
            "<button id='play'>Play and edit</button><input id='field' value='initial'>"
            "<audio id='audio' src='/tone.wav' loop></audio><script>const run=" + json.dumps(run) + ";"
            "const a=document.getElementById('audio'),f=document.getElementById('field');"
            "function report(v){fetch('/ok/report?run='+encodeURIComponent(run)+'&case=reopen&value='+encodeURIComponent(v))"
            ".then(r=>{if(r.status===204)document.title='reopen '+v});}"
            "a.play().then(()=>report('autoplay'),()=>report('blocked '+f.value));"
            "document.getElementById('play').onclick=()=>{f.value='changed';a.play().then(()=>report('playing '+f.value))};</script>").encode()
