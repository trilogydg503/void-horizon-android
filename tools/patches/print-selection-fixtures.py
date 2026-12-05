"""Fixture pages for PrintSelectionTest (owner request 2026-12-05, Print for selected text).

context_server.py (port 8724) gains:
  /password.html    a filled password field on the long-press stage (no Print there)
  /printmedia.html  selectable text on the stage and a Play button under it (Audio is King:
                    the tone keeps playing while Android's print dialog is open)
"""
from patch_support import apply

apply([
    ("tools/fixtures/context_server.py", [
        ('''    if path == "/clipread.html":
''', '''    if path == "/password.html":
        markup = ("<input id='p' type='password' class='stage' aria-label='fixture password' "
                  "value='fixture password words'><p>password fixture</p>")
        return page(run, "password ready", markup)
    if path == "/printmedia.html":
        # Print while audio plays: text to select on top, the play button under it.
        markup = (f"<p id='t' class='stage'>{WORDS * 3}</p>"
                  "<button id='b' class='stage' style='background:#0b2e3d'>Play tone</button>"
                  "<audio id='a' src='/tone.wav' loop></audio>")
        js = ("var a=document.getElementById('a');document.getElementById('b').addEventListener('click',function(){"
              "a.play().then(function(){setInterval(function(){"
              "report('media','t='+a.currentTime.toFixed(1)+' paused='+a.paused);},1000);},"
              "function(e){report('media','refused '+e.name);});});")
        return page(run, "printmedia ready", markup, js)
    if path == "/clipread.html":
'''),
    ]),
])
