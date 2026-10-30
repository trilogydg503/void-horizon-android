"""Slice 7c: real pinned list rules, distinct localhost/127.0.0.1 origins."""
import json
from urllib.parse import parse_qs


def page(query):
    q = parse_qs(query)
    run = q.get('run', [''])[0]
    if not run.startswith('sel-') or len(run) > 40 or not all(c.isalnum() or c == '-' for c in run):
        return b'invalid selection fixture'
    expected = {k: q.get(k, ['0'])[0] for k in ('el', 'ep', 'fb')}
    tail = '&'.join(['run=' + run] + [k + '=' + v for k, v in expected.items()])
    # Exact pinned rules: EasyList /advertising/banners/*$image;
    # EasyPrivacy /a8c-analytics.js; Fanboy 1-popupally-pro-code.js.
    paths = {'el': '/advertising/banners/photo.gif', 'ep': '/a8c-analytics.js/photo.gif',
             'fb': '/strict/1-popupally-pro-code.js/photo.gif', 'ok': '/ok/selection.gif'}
    urls = {key: 'http://127.0.0.1:8712' + path + '?' + tail + '&probe=' + key for key, path in paths.items()}
    return ('''<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1">
<title>selection pending</title><h1>Filter list selection</h1><script>
const run = ''' + json.dumps(run) + ', urls = ' + json.dumps(urls) + ''';
const state = {};
for (const [key, url] of Object.entries(urls)) {
  const image = new Image();
  const done = value => {
    state[key] = value;
    if (Object.keys(state).length === 4) document.title = 'selection ' + run + ': ' +
      ['el','ep','fb','ok'].map(k => k + '=' + state[k]).join(' ');
  };
  image.onload = () => done('loaded'); image.onerror = () => done('blocked'); image.src = url;
}
</script>''').encode()
