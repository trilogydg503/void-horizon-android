"""uBlock-style rules on any site (desktop BUG-143 parity), served on both fixture ports.

/site-scriptlet.html: the debug engine's rule `127.0.0.1##+js(set, vhSiteScriptlet, true)` must run
before this page's first (and only) script, which reports in its title whether it saw the value.
127.0.0.1 is not one of the static scriptlet hosts, so only the per-site registration made at the page
request can make it "ran".

/procedural.html: the debug rule `127.0.0.1##.vh-card:has-text(Sponsored)` (a procedural rule, the
kind uBlock filters writes as `#?#`) must hide the sponsored card and leave the plain one visible. The
page reports "hidden" once that holds, or "shown" after 6 s."""
PAGE = '''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<title>site scriptlet</title><p id="state">checking</p>
<script>
const run = (new URLSearchParams(location.search).get('run') || 'none').replace(/[^a-z0-9-]/gi, '');
const state = window.vhSiteScriptlet === true ? 'ran' : 'missing';
document.getElementById('state').textContent = state;
document.title = 'site-scriptlet ' + run + ' ' + state;
</script>'''

PROCEDURAL = '''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<title>procedural</title>
<div class="vh-card" id="ad">Sponsored offer</div>
<div class="vh-card" id="news">Plain news story</div>
<p id="state">checking</p>
<script>
const run = (new URLSearchParams(location.search).get('run') || 'none').replace(/[^a-z0-9-]/gi, '');
const shown = id => getComputedStyle(document.getElementById(id)).display !== 'none';
const started = Date.now();
function check() {
  const done = !shown('ad') && shown('news');
  if (!done && Date.now() - started < 6000) { setTimeout(check, 100); return; }
  const state = done ? 'hidden' : (shown('news') ? 'shown' : 'broken');
  document.getElementById('state').textContent = state;
  document.title = 'procedural ' + run + ' ' + state;
}
check();
</script>'''


def response(path):
    if path == "/site-scriptlet.html":
        return 200, "text/html; charset=utf-8", PAGE.encode(), {}
    if path == "/procedural.html":
        return 200, "text/html; charset=utf-8", PROCEDURAL.encode(), {}
    return None
