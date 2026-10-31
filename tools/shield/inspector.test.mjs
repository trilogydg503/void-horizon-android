import { test } from 'node:test';
import assert from 'node:assert/strict';
import { Inspection, inspectTarget, inspectType } from './src/inspector.js';

test('targets keep only scheme and registrable site', () => {
  const cases = {
    'https://user:secret@a.b.example.co.uk:8443/path/x?token=1#frag': 'https://example.co.uk',
    'http://tracker.example.com/pixel.gif?id=42': 'http://example.com',
    'wss://live.example.org/socket?session=abc': 'wss://example.org',
    'https://someone.github.io/page': 'https://someone.github.io',
    'http://127.0.0.1:8712/ads/blocked.js?run=insp': 'http · IP address',
    'http://[::1]:8080/': 'http · IP address',
    'http://localhost:8711/cold.html?run=insp': 'http · local name',
    'https://intranet/secret': 'https · local name',
    'http://abc.onion/x': 'http · separate network',
    'data:text/plain,hello': 'data',
    'blob:https://example.com/123': 'blob',
    'ftp://example.com/file': 'other scheme',
    'not a url': 'unreadable address',
  };
  for (const [url, expected] of Object.entries(cases)) assert.equal(inspectTarget(url), expected, url);
  for (const url of Object.keys(cases)) {
    const target = inspectTarget(url);
    for (const secret of ['secret', 'token', 'path', '8443', '8712', 'run=', 'pixel', 'session', '123', 'hello']) {
      assert.ok(!target.includes(secret), `${url} leaked ${secret}`);
    }
  }
});

test('resource types are a closed set', () => {
  assert.equal(inspectType('script'), 'script');
  assert.equal(inspectType('main_frame'), 'main_frame');
  assert.equal(inspectType('<img src=x>'), 'other');
  assert.equal(inspectType(undefined), 'other');
});

test('only the inspected tab produces events, and only while on', () => {
  const inspection = new Inspection();
  const details = { tabId: 7, type: 'script', url: 'http://127.0.0.1:8712/ads/x.js', timeStamp: 1000.4 };
  const page = { url: 'http://localhost:8711/cold.html' };
  assert.equal(inspection.record(details, 'blocked', page), null);
  inspection.set({ command: 'INSPECT', tabId: 7, on: true });
  assert.deepEqual(inspection.record(details, 'blocked', page), { event: 'REQUEST', tabId: 7, t: 1000,
    action: 'blocked', type: 'script', target: 'http · IP address', party: 'third' });
  assert.equal(inspection.record({ ...details, tabId: 8 }, 'blocked', page), null);
  assert.equal(inspection.record(details, 'invented', page), null);
  assert.equal(inspection.record({ ...details, type: 'main_frame', url: page.url }, 'allowed', page).party, 'first');
  assert.equal(inspection.record({ ...details, url: 'http://localhost:9999/x' }, 'allowed', page).party, 'first');
  inspection.set({ tabId: 8, on: true });
  assert.equal(inspection.record(details, 'blocked', page), null);
  inspection.stop(7);
  assert.equal(inspection.tabId, 8);
  inspection.stop(8);
  assert.equal(inspection.record({ ...details, tabId: 8 }, 'blocked', page), null);
  for (const bad of [{ tabId: -1, on: true }, { tabId: '7', on: true }, { tabId: 1.5, on: true }, { tabId: 7, on: 'yes' }]) {
    inspection.set(bad);
    assert.equal(inspection.tabId, null, JSON.stringify(bad));
  }
  inspection.set({ tabId: 7, on: true });
  inspection.set({ on: false });
  assert.equal(inspection.tabId, null);
});
