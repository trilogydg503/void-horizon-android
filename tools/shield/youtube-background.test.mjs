// BUG-105: model the site's independent inactivity/autonav guard, not just visibility.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const source = readFileSync(new URL("../../app/src/main/assets/shield/youtube-background.js", import.meta.url), "utf8");

function page(hidden = true) {
  const listeners = {}, events = [];
  class Document {}
  Object.defineProperty(Document.prototype, "hidden", { configurable: true, get: () => hidden });
  const document = new Document();
  document.addEventListener = (type, listener) => (listeners[type] ||= []).push(listener);
  class HTMLVideoElement {
    constructor() { Object.assign(this, { ended: false, duration: 3600, currentTime: 0 }); }
  }
  const site = { idle: true, autoplay: true, cancelled: false, starts: 0 };
  const window = {
    addEventListener() {},
    dispatchEvent(event) {
      events.push(event.type);
      if (event.type === "user-activity") site.idle = false;
    },
  };
  vm.runInNewContext(source, { window, document, Document, HTMLVideoElement, WeakSet, Event });
  const fire = (type, target, isTrusted = true) => {
    for (const listener of listeners[type] || []) listener({ target, isTrusted });
  };
  const end = (video) => {
    video.currentTime = video.duration;
    video.ended = true;
    fire("pause", video); // HTML's natural completion sends pause before ended.
    fire("ended", video);
    if (!site.idle && site.autoplay && !site.cancelled) site.starts++;
  };
  return { document, site, events, fire, end, video: () => new HTMLVideoElement() };
}

test("a long naturally ended background video releases only the site's idle guard", () => {
  const p = page(), video = p.video();
  p.fire("playing", video);
  // Model the independent 30-minute site timer firing while playback continues.
  p.site.idle = true;
  p.end(video);
  assert.equal(p.site.starts, 1);
  assert.equal(p.document.hidden, false); // page-facing shim; engine visibility was captured first
  assert.deepEqual(p.events, ["user-activity"]);
  p.fire("ended", video);
  assert.equal(p.events.length, 1); // duplicate/stale event does not refresh again
});

test("the site's autoplay Off and Cancel still prevent the next track", () => {
  for (const flag of ["autoplay", "cancelled"]) {
    const p = page(), video = p.video();
    p.site[flag] = flag === "cancelled";
    p.fire("playing", video);
    p.end(video);
    assert.equal(p.site.starts, 0);
  }
});

test("foreground completion, pause/stop, unloaded and never-played videos do not signal activity", () => {
  const visible = page(false), first = visible.video();
  visible.fire("playing", first);
  visible.end(first);
  assert.deepEqual(visible.events, []);
  for (const type of ["pause", "emptied", "abort"]) {
    const p = page(), video = p.video();
    p.fire("playing", video);
    p.fire(type, video);
    p.end(video);
    assert.deepEqual(p.events, []);
  }
  const p = page();
  p.end(p.video());
  assert.deepEqual(p.events, []);
});

test("synthetic events, live streams and premature end reports cannot enable the handoff", () => {
  const p = page(), fake = p.video();
  p.fire("playing", fake, false);
  p.end(fake);
  const live = p.video();
  p.fire("playing", live);
  live.duration = Infinity;
  p.end(live);
  const early = p.video();
  p.fire("playing", early);
  early.ended = true;
  p.fire("ended", early);
  assert.deepEqual(p.events, []);
});
