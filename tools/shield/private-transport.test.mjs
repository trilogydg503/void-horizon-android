import { test } from 'node:test';
import assert from 'node:assert/strict';
import { privateTransport } from './src/private-transport.js';

test('private ordinary HTTP upgrades to HTTPS despite an engine exception', () => {
  const cases = {
    'http://example.com/a?b=1': 'https://example.com/a?b=1',
    'http://example.com:80/': 'https://example.com/',
    'http://localhost.evil/': 'https://localhost.evil/',
    'http://127.0.0.1.evil/': 'https://127.0.0.1.evil/',
    'http://one.vh-http.invalid:8716/page': 'https://one.vh-http.invalid:8716/page',
  };
  for (const [url, secure] of Object.entries(cases)) {
    assert.deepEqual(privateTransport({ url, incognito: true }), { redirectUrl: secure }, url);
    assert.equal(privateTransport({ url, incognito: false }), null, url);
  }
});
test('private plaintext WebSockets and unparsable URLs stay cancelled', () => {
  for (const url of ['ws://example.com/', 'ws://one.vh-http.invalid:8716/ws', 'not a url']) {
    assert.deepEqual(privateTransport({ url, incognito: true }), { cancel: true }, url);
  }
  assert.equal(privateTransport({ url: 'ws://example.com/', incognito: false }), null);
});
test('secure protocols and genuine loopback fixtures retain their existing behavior', () => {
  for (const url of ['https://example.com/', 'wss://example.com/', 'http://localhost:8711/',
    'http://127.0.0.1:8712/', 'ws://127.0.0.1:8712/', 'http://[::1]/', 'http://x.localhost/']) {
    assert.equal(privateTransport({ url, incognito: true }), null, url);
  }
});
