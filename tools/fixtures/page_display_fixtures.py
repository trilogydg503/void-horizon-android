"""Inert visual/text and locked-viewport controls; reports only synthetic dimensions."""
PAGE = '''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<style>body{margin:0;background:#fff;color:#000}#marker{height:60px;background:#0ff09e}
#text{font:20px/1 monospace;white-space:nowrap;display:inline-block}input{font:20px sans-serif}</style>
<div id="marker"></div><span id="text">zephyr text sample</span><p><input value="keep this form"></p>
<script>
const run = new URLSearchParams(location.search).get('run');
let busy=false, again=false;
async function report(){
 if(busy){again=true;return;} busy=true;
 const q=new URLSearchParams({run,h:document.querySelector('#text').getBoundingClientRect().height.toFixed(1),
  scale:visualViewport.scale.toFixed(2),value:document.querySelector('input').value});
 try {const r=await fetch('/ok/page-display-report?'+q,{credentials:'omit',cache:'no-store'});
 if(r.ok){await r.text();document.title='display '+q.toString();}}finally{busy=false;if(again){again=false;report();}}
}
addEventListener('load',()=>requestAnimationFrame(()=>requestAnimationFrame(report)));
visualViewport.addEventListener('resize',report);
document.querySelector('input').addEventListener('input',report);
</script>'''


def response(path):
    if path == "/display/page.html":
        return 200, "text/html; charset=utf-8", PAGE.encode(), {}
    if path == "/ok/page-display-report":
        return 200, "text/plain", b"ack", {}
    return None
