import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { Request } from '@ghostery/adblocker';
import { WebExtensionBlocker } from '@ghostery/adblocker-webextension';
import { listSelection, selectedRecipe, selectionCanaries } from './src/list-selection.js';
import { canaryFailures } from './src/list-update.js';
import { loadStartupEngine, ListUpdater } from './src/updates.js';

test('selection rejects empty, unknown, nonboolean and all ads/tracker lists off', () => {
  for (const value of [null, {}, [], {easylist:false,easyprivacy:false,fanboy:true},
    {easylist:1,easyprivacy:true,fanboy:true}, {easylist:true,easyprivacy:true,fanboy:true,extra:true}]) {
    assert.throws(() => listSelection(value), /invalid-selection/);
  }
});

test('allow and future unattributed block canaries are never silently dropped', () => {
  const canaries=[{url:'https://example.com/',expect:'allow'},
    {url:'https://future-check.invalid/',expect:'block'},
    {url:'https://www.google-analytics.com/analytics.js',expect:'block'}];
  assert.deepEqual(selectionCanaries(canaries,['EasyList']),canaries.slice(0,2));
});

for (const variant of ['main', 'debug']) {
  const root = `../../app/src/${variant}/assets/shield/`;
  const info = JSON.parse(readFileSync(root + 'engine-info.json', 'utf8'));
  for (const easylist of [false,true]) for (const easyprivacy of [false,true]) {
    if (!easylist && !easyprivacy) continue;
    for (const mode of ['balanced','strict']) {
      test(`${variant}: ${easylist}/${easyprivacy} ${mode} excludes disabled lists from engine and downloads`, async () => {
        const recipe = selectedRecipe(info, mode, {easylist,easyprivacy,fanboy:true});
        assert.ok(recipe);
        const titles = [easylist && 'EasyList',easyprivacy && 'EasyPrivacy',
          mode === 'strict' && "Fanboy's Annoyance List"].filter(Boolean);
        assert.deepEqual(recipe.update.sources.map(s=>s.title), titles);
        assert.deepEqual(recipe.lists.map(s=>s.title), [...titles,'uBlock filters (YouTube subset)']);
        const bytes = new Uint8Array(readFileSync(root + (recipe.engineFile || 'engine.bin')));
        assert.equal(createHash('sha256').update(bytes).digest('hex'), recipe.engineSha256);
        const engine = WebExtensionBlocker.deserialize(bytes);
        assert.deepEqual(canaryFailures(engine,recipe.update.canaries,Request), []);
        const blocked = url => engine.match(Request.fromRawDetails({url,sourceUrl:'https://example.com/',type:'script'})).match;
        // These probes are covered by the pinned lists (also used in update-canaries.json).
        assert.equal(blocked('https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'),easylist);
        assert.equal(blocked('https://www.google-analytics.com/analytics.js'),easyprivacy);
        assert.equal(blocked('https://m.youtube.com/s/player/ad.js'),true);
        const old=globalThis.browser;
        const keys=[];
        globalThis.browser={storage:{local:{get:async k=>{keys.push(...k);return {};}}}};
        try {
          const loaded=await loadStartupEngine(recipe, async name=>new Uint8Array(readFileSync(root+name)));
          assert.deepEqual(loaded.state.lists.map(l=>l.title),recipe.lists.map(l=>l.title));
          const updater = new ListUpdater({info:recipe});
          assert.deepEqual(updater.sources('live').map(s=>s.title),titles);
          if (!easylist || !easyprivacy) assert.ok(keys.some(k=>k.endsWith(easylist?'.10':'.01')));
        } finally { globalThis.browser=old; }
      });
    }
  }
  test(`${variant}: Fanboy off leaves Balanced available and Strict unavailable`, () => {
    const selection={easylist:true,easyprivacy:true,fanboy:false};
    assert.equal(selectedRecipe(info,'strict',selection),null);
    assert.equal(selectedRecipe(info,'balanced',selection),info);
  });
}
