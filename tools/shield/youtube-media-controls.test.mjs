// Unit checks for app/src/main/assets/shield/youtube-media-controls.js in a fake page.
// Run: node --test youtube-media-controls.test.mjs   (part of `npm test`)
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const here = dirname(fileURLToPath(import.meta.url));
const source = readFileSync(join(here, "..", "..", "app", "src", "main", "assets", "shield", "youtube-media-controls.js"), "utf8");

test("release registration stays YouTube-only; debug differs only by the named loopback fixture", () => {
  const manifest = (variant) => JSON.parse(readFileSync(join(here, "..", "..", "app", "src", variant, "assets", "shield", "manifest.json"), "utf8"));
  const main = manifest("main"), debug = manifest("debug");
  const entry = main.content_scripts.find((s) => s.js.includes("youtube-media-controls.js"));
  assert.equal(entry.world, "MAIN");
  assert.equal(entry.run_at, "document_start");
  assert.equal(entry.all_frames, false);
  assert.deepEqual(entry.matches, [
    "*://youtube.com/*", "*://*.youtube.com/*", "*://youtube-nocookie.com/*",
    "*://*.youtube-nocookie.com/*", "*://youtubekids.com/*", "*://*.youtubekids.com/*",
  ]);
  const testEntry = debug.content_scripts.find((s) => s.js.includes("youtube-media-controls.js"));
  // Gecko match patterns cannot carry a port: a pattern with one never matches.
  for (const m of [...main.content_scripts, ...debug.content_scripts].flatMap((s) => s.matches)) {
    assert.doesNotMatch(m, /^[^/]*\/\/[^/]*:\d+\//, `port in match pattern ${m}`);
  }
  assert.equal(testEntry.matches.pop(), "http://localhost/youtube-controls.html*");
  const background = debug.content_scripts.find((s) => s.js.includes("youtube-background.js"));
  assert.equal(background.matches.pop(), "http://localhost/youtube-chain.html*");
  assert.deepEqual(debug, main);
});

function page({ topFrame = true, videos = [] } = {}) {
  class HTMLVideoElement {
    constructor(props) { Object.assign(this, { currentSrc: "blob:v", paused: true, duration: 60, currentTime: 0, playbackRate: 1 }, props); }
  }
  const listeners = {};
  const session = {
    handlers: {},
    positions: [],
    setActionHandler(action, handler) { this.handlers[action] = handler; },
    setPositionState(state) { this.positions.push(state); },
  };
  const window = {};
  window.top = topFrame ? window : {};
  const document = {
    elements: [],
    querySelectorAll: (selector) => (selector === "video" ? document.elements : []),
    addEventListener: (type, fn, capture) => { (listeners[type] ||= []).push({ fn, capture }); },
  };
  const context = vm.createContext({ window, document, navigator: { mediaSession: session }, HTMLVideoElement, Number, Math, Array, Object });
  vm.runInContext(source, context);
  document.elements = videos.map((props) => new HTMLVideoElement(props));
  const fire = (type, target) => (listeners[type] || []).forEach(({ fn }) => fn({ type, target }));
  return { session, listeners, document, fire, HTMLVideoElement };
}

test("only the top frame takes part", () => {
  const frame = page({ topFrame: false });
  assert.equal(Object.keys(frame.listeners).length, 0);
  const top = page();
  assert.ok(top.listeners.play.every((l) => l.capture === true));
  assert.equal(top.listeners.timeupdate, undefined);
});

test("playing video declares seek handlers and reports its position", () => {
  const p = page({ videos: [{ paused: false, currentTime: 20 }] });
  p.fire("play", p.document.elements[0]);
  assert.deepEqual(Object.keys(p.session.handlers).sort(), ["seekbackward", "seekforward", "seekto"]);
  // Objects made inside the vm sandbox have its own prototypes: compare a plain copy.
  assert.deepEqual(JSON.parse(JSON.stringify(p.session.positions.at(-1))), { duration: 60, playbackRate: 1, position: 20 });
  assert.equal(p.session.handlers.nexttrack, undefined); // YouTube's own track handlers are not touched
});

test("skips are 10 s by default and stay inside the video", () => {
  const p = page({ videos: [{ paused: false, currentTime: 20 }] });
  const video = p.document.elements[0];
  p.fire("play", video);
  p.session.handlers.seekforward({});
  assert.equal(video.currentTime, 30);
  p.session.handlers.seekbackward(undefined);
  assert.equal(video.currentTime, 20);
  p.session.handlers.seekforward({ seekOffset: 5 });
  assert.equal(video.currentTime, 25);
  p.session.handlers.seekto({ seekTime: 59.5 });
  assert.equal(video.currentTime, 59.5);
  p.session.handlers.seekforward({});
  assert.equal(video.currentTime, 60);
  p.session.handlers.seekto({ seekTime: -3 });
  assert.equal(video.currentTime, 0);
  p.session.handlers.seekto({ seekTime: "12" });
  assert.equal(video.currentTime, 0); // not a number: ignored
});

test("live streams offer no synthetic seeking", () => {
  const p = page({ videos: [{ paused: false, duration: Infinity, currentTime: 100 }] });
  const video = p.document.elements[0];
  p.fire("play", video);
  assert.equal(p.session.positions.length, 0);
  assert.equal(Object.keys(p.session.handlers).length, 0);
  assert.equal(video.currentTime, 100);
});

test("finite-to-live and unloaded transitions clear stale position and actions", () => {
  const p = page({ videos: [{ paused: false, currentTime: 20 }] });
  const video = p.document.elements[0];
  p.fire("playing", video);
  const stale = p.session.handlers.seekforward;
  video.duration = Infinity;
  p.fire("durationchange", video);
  assert.equal(p.session.positions.at(-1), undefined);
  assert.ok(Object.values(p.session.handlers).every((h) => h === null));
  stale({});
  assert.equal(video.currentTime, 20);
  video.duration = 60;
  p.fire("loadedmetadata", video);
  assert.equal(p.session.positions.at(-1).position, 20);
  video.currentSrc = "";
  p.fire("emptied", video);
  assert.equal(p.session.positions.at(-1), undefined);
  assert.ok(Object.values(p.session.handlers).every((h) => h === null));
});

test("existing track handlers survive and seeking never starts paused media", () => {
  const p = page({ videos: [{ paused: true, currentTime: 20 }] });
  const next = () => {};
  p.session.handlers.nexttrack = next;
  p.session.handlers.previoustrack = next;
  p.fire("loadedmetadata", p.document.elements[0]);
  p.session.handlers.seekforward({ seekOffset: -5 });
  assert.equal(p.document.elements[0].currentTime, 30);
  assert.equal(p.document.elements[0].paused, true);
  assert.equal(p.session.handlers.nexttrack, next);
  assert.equal(p.session.handlers.previoustrack, next);
});

test("events from other elements or a background video are ignored", () => {
  const p = page({ videos: [{ paused: true, currentTime: 3 }, { paused: false, currentTime: 40 }] });
  p.fire("play", { notAVideo: true });
  p.fire("pause", p.document.elements[0]); // not the one being watched
  assert.equal(p.session.positions.length, 0);
  p.fire("seeked", p.document.elements[1]);
  assert.equal(p.session.positions.at(-1).position, 40);
});
