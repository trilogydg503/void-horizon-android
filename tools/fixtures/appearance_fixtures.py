"""Appearance → Theme: a page with both designs. The title names a per-load id and the design the browser
reports (prefers-color-scheme), and follows live changes, so a test can tell a live switch from a reload."""
PAGE = '''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark"><title>appearance</title>
<style>body{font:20px sans-serif;margin:24px}@media (prefers-color-scheme: dark){#design::after{content:"dark design"}}
@media (prefers-color-scheme: light){#design::after{content:"light design"}}</style>
<p id="design"></p>
<script>
const run = (new URLSearchParams(location.search).get('run') || 'none').replace(/[^a-z0-9-]/gi, '');
const load = Math.random().toString(36).slice(2, 10);
const dark = matchMedia('(prefers-color-scheme: dark)');
const show = () => { document.title = 'appearance ' + run + ' ' + load + ' ' + (dark.matches ? 'dark' : 'light'); };
dark.addEventListener('change', show);
show();
</script>'''


def response(path):
    if path == "/appearance.html":
        return 200, "text/html; charset=utf-8", PAGE.encode(), {}
    return None
