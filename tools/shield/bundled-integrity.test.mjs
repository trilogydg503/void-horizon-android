import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {loadStartupEngine, ListUpdater} from './src/updates.js';
import {ENGINE_VERSION} from '@ghostery/adblocker';
import {RECORD_SCHEMA} from './src/list-update.js';

test('BUG-084: a valid Balanced binary cannot masquerade as bundled Strict', async () => {
  const info=JSON.parse(readFileSync('../../app/src/main/assets/shield/engine-info.json','utf8'));
  const balanced=new Uint8Array(readFileSync('../../app/src/main/assets/shield/engine.bin'));
  const old=globalThis.browser;
  globalThis.browser={storage:{local:{get:async()=>({})}}};
  try { await assert.rejects(loadStartupEngine(info.strict,async()=>balanced),/bundled-integrity/); }
  finally { globalThis.browser=old; }
});

test('BUG-084: explicit bundled choice also rejects substitution', async () => {
  const info=JSON.parse(readFileSync('../../app/src/main/assets/shield/engine-info.json','utf8')).strict;
  const wrong=new Uint8Array(readFileSync('../../app/src/main/assets/shield/engine.bin'));
  const old=globalThis.browser;
  globalThis.browser={storage:{local:{get:async()=>({'updates.v1.live.strict':{current:{choice:'bundled'}}})}}};
  try { await assert.rejects(loadStartupEngine(info,async()=>wrong),/bundled-integrity/); }
  finally { globalThis.browser=old; }
});

test('BUG-084: bad bundled rollback leaves storage and active rules untouched', async () => {
  const info=JSON.parse(readFileSync('../../app/src/main/assets/shield/engine-info.json','utf8')).strict;
  const right=new Uint8Array(readFileSync('../../app/src/main/assets/shield/engine-strict.bin'));
  const wrong=new Uint8Array(readFileSync('../../app/src/main/assets/shield/engine.bin'));
  const record={schema:RECORD_SCHEMA,engineFormat:ENGINE_VERSION,composition:info.update.composition,
    sha256:info.engineSha256,bytes:right,lists:info.lists};
  const old=globalThis.browser;
  let writes=0, swaps=0;
  globalThis.browser={storage:{local:{get:async()=>({'updates.v1.live.strict':{current:record}}),set:async()=>{writes++;}}}};
  try {
    const updater=new ListUpdater({info,loadAsset:async()=>wrong,activate:async()=>{swaps++;}});
    assert.equal((await updater.revert()).outcome,'failed');
    assert.equal(writes,0);
    assert.equal(swaps,0);
  } finally { globalThis.browser=old; }
});
