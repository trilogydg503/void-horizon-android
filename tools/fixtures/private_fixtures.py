"""Same-origin temporary storage probes; only synthetic values enter fixture logs."""
import json


def private_response(path, query, run, third):
    if path != "/private/storage.html":
        return None
    key = "vh-private-" + "".join(c for c in query.get("key", [run])[0] if c.isalnum())[:40]
    value = "".join(c for c in query.get("set", [""])[0] if c.isalnum())[:40]
    body = (
        "<!doctype html><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>private pending</title><style>body{margin:0;background:#05080b;color:#fff;font:16px sans-serif}"
        "button{height:220px;width:100%;background:#0b3d2e;color:#fff;font-size:24px;border:0}</style>"
        "<button id='popup'>Open private popup</button><p id='result'></p><script>"
        f"const KEY={json.dumps(key)},VALUE={json.dumps(value)},RUN={json.dumps(run)};"
        "const cookies=()=>document.cookie.split('; ').find(x=>x.startsWith(KEY+'='))?.split('=')[1]||'empty';"
        "const before=cookies();const old=localStorage.getItem(KEY)||'empty';"
        "if(VALUE==='clear'){document.cookie=KEY+'=; Path=/private/; Max-Age=0';localStorage.removeItem(KEY);}"
        "else if(VALUE){document.cookie=KEY+'='+VALUE+'; Path=/private/; SameSite=Lax';localStorage.setItem(KEY,VALUE);}"
        "const result='cookie='+before+' storage='+old+' now='+cookies()+'/'+(localStorage.getItem(KEY)||'empty');"
        "document.title='private '+RUN+' '+result;document.getElementById('result').textContent=result;"
        f"fetch('{third}/ok/private-report?run='+RUN+'&key='+KEY+'&state='+encodeURIComponent(result));"
        f"new Image().src='{third}/ads/pixel.gif?run='+RUN;new Image().src='{third}/ok/photo.gif?run='+RUN;"
        "document.getElementById('popup').onclick=()=>window.open('/private/storage.html?run='+RUN+'popup&key='+KEY.replace('vh-private-',''),'_blank');"
        "</script>"
    )
    return 200, "text/html; charset=utf-8", body.encode(), None
