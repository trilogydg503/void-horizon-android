// Runs the uBO scriptlets the Shield engine injects on a YouTube watch page inside an
// isolated Node vm context (no network, no browser), against the sanitized player-response
// fixture. Proves the shipped scriptlet code strips the ad fields and keeps the video fields.
// Used by youtube-regression.test.mjs; not shipped in the app.
import vm from "node:vm";
import { CosmeticFilter } from "@ghostery/adblocker";

/** A minimal page-like global for scriptlets: same-realm JSON/Proxy, fake location/document. */
export function pageContext(pageUrl, extras = {}) {
  const location = new URL(pageUrl);
  const document = {
    location, currentScript: null, readyState: "loading", documentElement: {},
    addEventListener() {}, removeEventListener() {}, querySelectorAll: () => [], querySelector: () => null,
  };
  const sandbox = {
    console: { log() {}, info() {}, warn() {}, error() {}, debug() {} },
    document, location, navigator: { userAgent: "fixture" },
    setTimeout, clearTimeout, queueMicrotask,
    // Own subclasses: a scriptlet that patches a prototype cannot leak into Node's globals.
    EventTarget: class extends EventTarget {}, Event: class extends Event {},
    Request: class extends Request {}, Response: class extends Response {}, Headers: class extends Headers {},
    fetch: () => Promise.reject(new Error("no network in the offline check")),
    ...extras,
  };
  const context = vm.createContext(sandbox);
  vm.runInContext("var self = globalThis; var window = globalThis;", context);
  if (!extras.XMLHttpRequest) vm.runInContext("var XMLHttpRequest = class extends EventTarget {};", context);
  return context;
}

/** fetch() that answers every request with `body` (JSON), recording the URLs asked for. */
export function fixtureFetch(body, seen = []) {
  return async (input) => {
    seen.push(typeof input === "string" ? input : input.url);
    return new Response(body, { status: 200, headers: { "content-type": "application/json" } });
  };
}

/** XMLHttpRequest stand-in that answers with `body`; scriptlets subclass it like the real one. */
export function fixtureXhr(body) {
  return class FixtureXMLHttpRequest extends EventTarget {
    constructor() { super(); this.readyState = 0; this.status = 0; this.responseType = ""; this.onload = null; this.onreadystatechange = null; }
    open(method, url) { this.method = method; this.responseURL = String(url); this.readyState = 1; }
    setRequestHeader() {}
    getAllResponseHeaders() { return "content-type: application/json\r\n"; }
    getResponseHeader(name) { return name.toLowerCase() === "content-type" ? "application/json" : null; }
    send() {
      setTimeout(() => {
        this.readyState = 4;
        this.status = 200;
        for (const type of ["readystatechange", "load", "loadend"]) {
          const handler = this[`on${type}`];
          if (typeof handler === "function") handler.call(this, new Event(type));
          this.dispatchEvent(new Event(type));
        }
      }, 0);
    }
    get response() { return this.readyState === 4 ? (this.responseType === "json" ? JSON.parse(body) : body) : ""; }
    get responseText() { return this.readyState === 4 ? body : ""; }
  };
}

/** The exact script the engine would inject for one rule (resources from the engine). */
export function scriptFor(engine, rule) {
  const filter = CosmeticFilter.parse(rule);
  if (!filter || !filter.isScriptInject()) throw new Error(`not a scriptlet rule: ${rule}`);
  const script = filter.getScript(engine.resources.getScriptlet.bind(engine.resources));
  if (script === undefined) throw new Error(`scriptlet resource missing: ${rule}`);
  return script;
}

/** Runs scripts like the background does (each wrapped, errors contained) and reports errors. */
export function runScripts(context, scripts) {
  const errors = [];
  for (const s of scripts) {
    try {
      vm.runInContext(`(function(){${s}\n})();`, context, { timeout: 2000 });
    } catch (e) {
      errors.push(String(e));
    }
  }
  return errors;
}

/** Copies a value out of the vm realm as plain JSON. */
export function plain(context, expression) {
  const text = vm.runInContext(`JSON.stringify(${expression})`, context, { timeout: 2000 });
  return text === undefined ? undefined : JSON.parse(text);
}
