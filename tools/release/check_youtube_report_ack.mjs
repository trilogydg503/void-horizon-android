import assert from "node:assert/strict";
import vm from "node:vm";
import fs from "node:fs";

const { html, success } = JSON.parse(fs.readFileSync(0, "utf8"));
const source = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const events = {}, requests = [];
class MediaSession { setActionHandler() {} }
const video = { currentTime: 1, paused: false, addEventListener: (name, callback) => { events[name] = callback; } };
const document = { title: "idle", querySelector: () => video, getElementById: () => ({}) };
vm.runInNewContext(source, {
  document, navigator: { mediaSession: new MediaSession() }, MediaSession,
  MediaMetadata: class {}, Image: class {},
  fetch: (url, options) => new Promise(resolve => requests.push({ url, options, resolve })),
});
events.playing();
assert.match(document.title, / playing=1 /);
assert.match(document.title, / reportedPlaying=0$/);
assert.equal(requests.length, 1);
assert.match(requests[0].url, /&ev=playing&/);
assert.equal(requests[0].options.credentials, "omit");
let finishBody;
requests[0].resolve({ ok: success, text: () => new Promise(resolve => { finishBody = resolve; }) });
await new Promise(setImmediate);
assert.match(document.title, / reportedPlaying=0$/);
if (success) finishBody("ok");
await new Promise(setImmediate);
assert.match(document.title, success ? / reportedPlaying=1$/ : / reportedPlaying=0$/);
console.log("PASS: playing evidence waits for a complete successful server response");
