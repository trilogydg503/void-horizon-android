import { test } from 'node:test';
import assert from 'node:assert/strict';
import { blocksPrivateTransport } from './src/private-transport.js';

test('private ordinary HTTP and WebSockets stay blocked despite an engine exception', () => {
  for (const url of ['http://example.com/a', 'ws://example.com/', 'http://localhost.evil/',
    'http://127.0.0.1.evil/', 'http://one.vh-http.invalid:8716/page']) {
    assert.equal(blocksPrivateTransport({ url, incognito: true }), true, url);
    assert.equal(blocksPrivateTransport({ url, incognito: false }), false, url);
  }
});
test('secure protocols and genuine loopback fixtures retain their existing behavior', () => {
  for (const url of ['https://example.com/', 'wss://example.com/', 'http://localhost:8711/',
    'http://127.0.0.1:8712/', 'ws://127.0.0.1:8712/', 'http://[::1]/', 'http://x.localhost/']) {
    assert.equal(blocksPrivateTransport({ url, incognito: true }), false, url);
  }
});
