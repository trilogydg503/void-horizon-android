import assert from 'node:assert/strict';
import test from 'node:test';
import { SitePolicy, offMatchPatterns, siteKey } from './src/site-policy.js';

test('BUG-005: Off sites become scriptlet exclusion patterns (subdomains for domains, exact for IP/localhost)', () => {
  assert.deepEqual(offMatchPatterns(new Set(['youtube.com', 'localhost', '127.0.0.1'])),
    ['*://127.0.0.1/*', '*://localhost/*', '*://youtube.com/*', '*://*.youtube.com/*']);
  assert.deepEqual(offMatchPatterns(new Set()), []);
});

test('PSL scopes co.uk, private hosting suffixes, IDNA, IP and localhost exactly', () => {
  assert.equal(siteKey('https://shop.example.co.uk:8443/a'), 'example.co.uk');
  assert.equal(siteKey('https://example.co.uk.evil.com/'), 'evil.com');
  assert.equal(siteKey('https://one.github.io/'), 'one.github.io');
  assert.equal(siteKey('https://two.github.io/'), 'two.github.io');
  assert.equal(siteKey('https://BÜCHER.de./'), 'xn--bcher-kva.de');
  assert.equal(siteKey('http://localhost:8713/'), 'localhost');
  assert.equal(siteKey('http://127.0.0.1:8713/'), '127.0.0.1');
  assert.equal(siteKey('https://alpha.unknownsuffix/'), 'alpha.unknownsuffix');
  assert.equal(siteKey('file:///tmp/x'), null);
});

function load(policy, overrides = {}) {
  return policy.observe({ tabId: 1, requestId: 'doc1', type: 'main_frame', url: 'https://example.co.uk/', incognito: false, ...overrides });
}

test('normal exceptions do not exempt lookalikes, private sessions or unassociated workers', () => {
  const p = new SitePolicy();
  const a = load(p);
  assert(p.setMode({tabId: 1, generation: a.generation, site: 'example.co.uk', off: true}));
  assert(p.disabled(a));
  assert(p.disabled(load(p, {tabId: 2, url: 'https://sub.example.co.uk/'})));
  assert(!p.disabled(load(p, {tabId: 3, url: 'https://example.co.uk.evil.com/'})));
  const privatePage = load(p, {tabId: 4, incognito: true});
  assert(!p.disabled(privatePage));
  assert(!p.setMode({tabId: 4, generation: privatePage.generation, site: 'example.co.uk', off: true}));
  assert(!p.disabled(p.observe({tabId: -1, type: 'xmlhttprequest'})));
});

test('duplicates, redirect hops, reload reset and stale callbacks have defined counts', () => {
  const p = new SitePolicy();
  const a = load(p);
  p.count(a, 'blocked1'); p.count(a, 'blocked1');
  assert.equal(p.snapshot(a).blocked, 1);
  const redirect = load(p, {url: 'https://example.co.uk/next'});
  assert.strictEqual(redirect, a);
  const next = load(p, {requestId: 'doc2'});
  p.count(a, 'late');
  assert.equal(p.snapshot(next).blocked, 0);
  assert(!p.setMode({tabId: 1, generation: a.generation, site: 'example.co.uk', off: true}));
});

test('bounded count, canonical saved preferences and restore', () => {
  const p = new SitePolicy();
  p.initialize(['one.github.io', 'example.co.uk']);
  assert(p.disabled(load(p)));
  assert.throws(() => p.initialize(['co.uk']));
  const a = load(p);
  for (let i=0; i<5000; i++) p.count(a, String(i));
  assert.equal(p.snapshot(a).blocked, 4096);
  assert.equal(p.snapshot(a).capped, true);
});

test('same-document URL updates retain counts and cannot change origins', () => {
  const p = new SitePolicy();
  const a = load(p);
  p.count(a, 'one');
  assert.strictEqual(p.sameDocumentUrl(1, 'https://example.co.uk/next#section'), a);
  assert.equal(p.snapshot(a).blocked, 1);
  assert.equal(p.sameDocumentUrl(1, 'https://evil.com/'), null);
  assert.equal(p.snapshot(a).site, 'example.co.uk');
});
