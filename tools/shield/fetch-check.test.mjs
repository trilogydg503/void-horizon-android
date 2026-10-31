// Slice 10a: CHECK decides an app image fetch like the tab's own image request, with the
// engines that ship in the app.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { WebExtensionBlocker } from '@ghostery/adblocker-webextension';
import { checkImageFetch, MAX_CHECK_URL } from './src/fetch-check.js';
import { SitePolicy } from './src/site-policy.js';

const repo = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
const load = (variant) => WebExtensionBlocker.deserialize(
  new Uint8Array(readFileSync(join(repo, 'app', 'src', variant, 'assets', 'shield', 'engine.bin'))));
const release = load('main');
const debug = load('debug');

function policyWith(url, { tabId = 3, isPrivate = false, off = [] } = {}) {
  const policy = new SitePolicy();
  policy.initialize(off);
  const page = policy.observe({ tabId, type: 'main_frame', requestId: 'r1', url, incognito: isPrivate });
  return { policy, page };
}
const ask = (page, url, extra = {}) =>
  ({ request: 1, tabId: page.tabId, generation: page.generation, private: page.private, url, ...extra });

// The phone fixture (tools/fixtures/context_server.py) page and its cross-origin image host.
const FIXTURE_PAGE = 'http://localhost:8724/image.html?run=t';
const FIXTURE_BLOCKED = 'http://127.0.0.1:8724/beacon.js?run=t&case=blocked';

test('an ordinary image is allowed with its own address', () => {
  const { policy, page } = policyWith('https://news.example/story');
  const url = 'https://cdn.example/photo.jpg?w=800';
  assert.deepEqual(checkImageFetch(ask(page, url), policy, release), { decision: 'allow', url });
});

test('an ad image is blocked as the page would block it', () => {
  const { policy, page } = policyWith('https://news.example/story');
  const ad = 'https://securepubads.g.doubleclick.net/pagead/ad.gif';
  assert.equal(checkImageFetch(ask(page, ad), policy, release).decision, 'blocked');
});

test('the phone fixture blocked image is blocked by the debug engine, its images allowed', () => {
  const { policy, page } = policyWith(FIXTURE_PAGE);
  assert.equal(checkImageFetch(ask(page, FIXTURE_BLOCKED), policy, debug).decision, 'blocked');
  for (const ok of ['http://localhost:8724/img.png?run=t&case=dl', 'http://127.0.0.1:8724/img.png?run=t&case=x']) {
    assert.equal(checkImageFetch(ask(page, ok), policy, debug).decision, 'allow', ok);
  }
});

test('Off for this site allows what Balanced would block, never in private tabs', () => {
  const normal = policyWith(FIXTURE_PAGE, { off: ['localhost'] });
  assert.deepEqual(checkImageFetch(ask(normal.page, FIXTURE_BLOCKED), normal.policy, debug),
    { decision: 'off', url: FIXTURE_BLOCKED });
  const priv = policyWith(FIXTURE_PAGE, { off: ['localhost'], isPrivate: true });
  assert.equal(checkImageFetch(ask(priv.page, FIXTURE_BLOCKED), priv.policy, debug).decision, 'blocked');
});

test('private tabs upgrade plain HTTP and check the upgraded address', () => {
  const { policy, page } = policyWith('https://news.example/', { isPrivate: true });
  assert.deepEqual(checkImageFetch(ask(page, 'http://cdn.example/p.png'), policy, release),
    { decision: 'allow', url: 'https://cdn.example/p.png' });
  const loop = 'http://127.0.0.1:8724/img.png';
  assert.deepEqual(checkImageFetch(ask(page, loop), policy, release), { decision: 'allow', url: loop });
});

test('a changed page, other tab or wrong mode is refused', () => {
  const { policy, page } = policyWith('https://news.example/');
  const url = 'https://cdn.example/p.png';
  assert.equal(checkImageFetch(ask(page, url, { generation: page.generation + 1 }), policy, release).decision, 'page-changed');
  assert.equal(checkImageFetch(ask(page, url, { tabId: 99 }), policy, release).decision, 'page-changed');
  assert.equal(checkImageFetch(ask(page, url, { tabId: '3' }), policy, release).decision, 'page-changed');
  assert.equal(checkImageFetch(ask(page, url, { private: true }), policy, release).decision, 'page-changed');
});

test('only plain web addresses are checked', () => {
  const { policy, page } = policyWith('https://news.example/');
  for (const bad of ['data:image/png;base64,AAAA', 'blob:https://news.example/1', 'javascript:alert(1)',
    'https://user:pw@cdn.example/p.png', 'not a url', 42, null, 'https://cdn.example/' + 'x'.repeat(MAX_CHECK_URL)]) {
    assert.equal(checkImageFetch(ask(page, bad), policy, release).decision, 'invalid', String(bad).slice(0, 40));
  }
});

test('no rules means no fetch', () => {
  const { policy, page } = policyWith('https://news.example/');
  assert.equal(checkImageFetch(ask(page, 'https://cdn.example/p.png'), policy, null).decision, 'unavailable');
});
