// YouTube Y2: "Remove YouTube video ads" decides every registered scriptlet, so the registered
// hosts must stay YouTube's (plus the debug fixture host). Run: npm test.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { DEFAULT_YOUTUBE_ADS, scriptletHostsFor, youtubeAdsSetting } from "./src/youtube-ads.js";
import { YOUTUBE_HOSTS, isYouTubeHost } from "./youtube-subset.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const assets = (variant) => join(here, "..", "..", "app", "src", variant, "assets", "shield");

function hostLists(value, out = []) {
  if (Array.isArray(value)) value.forEach((v) => hostLists(v, out));
  else if (value && typeof value === "object") {
    for (const [key, v] of Object.entries(value)) {
      if (key === "scriptletHosts") out.push(v);
      else hostLists(v, out);
    }
  }
  return out;
}

test("the setting is on by default and only booleans are accepted", () => {
  assert.equal(DEFAULT_YOUTUBE_ADS, true);
  assert.equal(youtubeAdsSetting(undefined), true);
  assert.equal(youtubeAdsSetting(true), true);
  assert.equal(youtubeAdsSetting(false), false);
  for (const bad of [null, 0, 1, "false", "true", {}, []]) assert.throws(() => youtubeAdsSetting(bad));
});

test("off registers no scriptlet host; on registers every host unchanged", () => {
  assert.deepEqual(scriptletHostsFor(YOUTUBE_HOSTS, false), []);
  assert.deepEqual(scriptletHostsFor(YOUTUBE_HOSTS, true), YOUTUBE_HOSTS);
});

test("release scriptlet hosts are YouTube's only, so the switch covers nothing else", () => {
  const lists = hostLists(JSON.parse(readFileSync(join(assets("main"), "engine-info.json"), "utf8")));
  assert.ok(lists.length >= 1);
  for (const hosts of lists) {
    assert.deepEqual(hosts, YOUTUBE_HOSTS);
    assert.ok(hosts.every(isYouTubeHost));
  }
});

test("debug adds only the fixture host to YouTube's", () => {
  const lists = hostLists(JSON.parse(readFileSync(join(assets("debug"), "engine-info.json"), "utf8")));
  assert.ok(lists.length >= 1);
  for (const hosts of lists) assert.deepEqual(hosts, [...YOUTUBE_HOSTS, "localhost"]);
});

test("the bundled background asks the setting before registering scriptlets", () => {
  const bundle = readFileSync(join(assets("main"), "background.js"), "utf8");
  assert.match(bundle, /YOUTUBE_ADS_RESULT/);
  assert.match(bundle, /scriptletHostsFor\(hosts, removeYouTubeAds\)/);
});
