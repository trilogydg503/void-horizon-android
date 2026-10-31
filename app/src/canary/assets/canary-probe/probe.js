// Canary probe content script (canary build type only; app/src/canary). Runs at
// document_start on YouTube pages:
//   1. keeps every media element muted (backup for mute-guard.js, which runs in the page);
//   2. once per second for 60 s, samples the player's ad state ("ad-showing" class, ad
//      overlay/badge elements), the video position, error/consent screens, YouTube's
//      ad-blocker refusal (signal names only), and ad
//      endpoints the page loaded (from the page's own Resource Timing, host + path only);
//   3. while the player waits for a tap, reports where its own play button is in the page view
//      (`tap`, device pixels); the canary script taps there, because VOID HORIZON starts
//      media only after a real user gesture (autoplay requests are denied);
//   4. after 60 s pauses the video, so each video plays once for about 60 s.
// It reads the page; it never clicks anything and never blocks requests.
"use strict";

(() => {
  const WINDOW_MS = 60_000;
  const NO_VIDEO_GIVE_UP_MS = 30_000;
  const PLAY_BUTTONS = ".ytp-large-play-button, .ytmCuedOverlayPlayButton, #player-control-overlay button[aria-label]";
  const AD_ELEMENTS = {
    overlay: ".ytp-ad-player-overlay, .ytp-ad-player-overlay-layout",
    preview: ".ytp-ad-preview-container",
    badge: ".ytp-ad-badge, .ytp-ad-simple-ad-badge, .ytp-ad-text",
    skip: ".ytp-ad-skip-button-container, .ytp-skip-ad-button, .ytp-ad-skip-button-modern",
    companion: "ytm-companion-ad-renderer",
    slot: "ad-slot-renderer, ytd-ad-slot-renderer",
    promoted: "ytm-promoted-sparkles-web-renderer, ytd-promoted-sparkles-web-renderer",
  };
  const ERROR_SCREENS = ".ytp-error, ytm-player-error-message-renderer, .player-error-message-container, yt-playability-error-supported-renderers";
  const CONSENT = "ytm-consent-bump-v2-renderer, ytd-consent-bump-v2-lightbox";
  // YouTube's ad-blocker refusal (desktop BUG-128, 2026-10-31). Only the names in
  // refusalSignals() are reported; the page text never leaves the probe.
  const ENFORCEMENT = "ytm-enforcement-message-view-model, ytd-enforcement-message-view-model, yt-enforcement-message-view-model";
  const REFUSAL_CONTAINERS = `${ERROR_SCREENS}, ${ENFORCEMENT}, tp-yt-paper-dialog, ytd-popup-container, ytm-popup-container, bottom-sheet-container, #movie_player`;
  const REFUSAL_TEXT = /ad ?blockers? (?:violate|are not allowed)|allow youtube ads/i;

  const started = Date.now();
  let patterns = [];
  let videoSince = 0;
  let done = false;
  let seenEntries = 0;
  const leaked = new Set();

  function mute(el) {
    try {
      if (!el.muted) el.muted = true;
      if (el.volume !== 0) el.volume = 0;
    } catch (e) { /* element gone */ }
  }
  function muteAll(root) {
    if (root && root.querySelectorAll) for (const el of root.querySelectorAll("video, audio")) mute(el);
  }
  // Media events do not bubble; capture-phase listeners on the document see them all.
  document.addEventListener("play", (e) => mute(e.target), true);
  document.addEventListener("playing", (e) => mute(e.target), true);
  document.addEventListener("volumechange", (e) => { if (!e.target.muted || e.target.volume !== 0) mute(e.target); }, true);
  new MutationObserver((records) => {
    for (const r of records) for (const n of r.addedNodes) {
      if (n.nodeType !== 1) continue;
      if (n.tagName === "VIDEO" || n.tagName === "AUDIO") mute(n);
      else muteAll(n);
    }
  }).observe(document, { childList: true, subtree: true });

  try { performance.setResourceTimingBufferSize(5000); } catch (e) { /* not supported */ }
  browser.runtime.sendMessage({ kind: "config" }).then((c) => {
    patterns = (c && Array.isArray(c.patterns) ? c.patterns : []).map((p) => new RegExp(p));
  }, () => {});

  // Hidden by Shield's cosmetics (display: none) or an empty container (0 x 0) is not an ad on screen.
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== "hidden";
  };
  const anyVisible = (selector) => [...document.querySelectorAll(selector)].some(visible);

  function videoId() {
    try {
      const v = new URL(location.href).searchParams.get("v");
      return /^[A-Za-z0-9_-]{11}$/.test(v || "") ? v : null;
    } catch (e) { return null; }
  }

  function screenState() {
    if (location.hostname === "consent.youtube.com" || anyVisible(CONSENT)) return "consent";
    const errors = [...document.querySelectorAll(ERROR_SCREENS)].filter(visible);
    if (errors.length === 0) return "ok";
    // Classify only; page text is never reported.
    const text = errors.map((e) => (e.innerText || "").slice(0, 500)).join(" ").toLowerCase();
    if (text.includes("bot")) return "bot";
    if (text.includes("unavailable") || text.includes("not available") || text.includes("private")) return "unavailable";
    return "error";
  }

  function refusalSignals() {
    const out = [];
    if (anyVisible(ENFORCEMENT)) out.push("enforcement-element");
    const text = [...document.querySelectorAll(REFUSAL_CONTAINERS)].filter(visible)
      .map((e) => (e.innerText || "").slice(0, 2000)).join(" ");
    if (REFUSAL_TEXT.test(text)) out.push("ad-blocker-text");
    return out;
  }

  function newLeaks() {
    const out = [];
    let entries = [];
    try { entries = performance.getEntriesByType("resource"); } catch (e) { return out; }
    for (let i = seenEntries; i < entries.length; i++) {
      const name = entries[i].name;
      if (!patterns.some((p) => p.test(name))) continue;
      try {
        const u = new URL(name);
        const key = (u.hostname + u.pathname).slice(0, 120);
        if (!leaked.has(key)) { leaked.add(key); out.push(key); }
      } catch (e) { /* not a URL */ }
    }
    seenEntries = entries.length;
    return out.slice(0, 10);
  }

  /**
   * Position of the player's play button (or the player's center) in device pixels relative to
   * the page view. The script adds the page view's place on the screen (GeckoView reports
   * mozInnerScreenX/Y as 0 here, so the page cannot know it).
   */
  function tapTarget(video) {
    const button = [...document.querySelectorAll(PLAY_BUTTONS)].find(visible);
    const box = (button || document.getElementById("movie_player") || video).getBoundingClientRect();
    if (box.width <= 0 || box.height <= 0 || box.top < 0 || box.top + box.height / 2 > innerHeight) return null;
    const dpr = window.devicePixelRatio || 1;
    const x = Math.round((box.left + box.width / 2) * dpr);
    const y = Math.round((box.top + box.height / 2) * dpr);
    return Number.isFinite(x) && Number.isFinite(y) ? [x, y] : null;
  }

  function sample(phase) {
    const video = document.querySelector("#movie_player video, video.html5-main-video, video");
    const player = document.getElementById("movie_player") || document.querySelector(".html5-video-player");
    const adEls = Object.keys(AD_ELEMENTS).filter((k) => anyVisible(AD_ELEMENTS[k]));
    const s = {
      phase,
      v: videoId(),
      host: location.hostname,
      t: Date.now() - started,
      ad: !!player && (player.classList.contains("ad-showing") || player.classList.contains("ad-interrupting")),
      adEls,
      state: screenState(),
      refusal: refusalSignals(),
      leaks: newLeaks(),
    };
    if (video) {
      mute(video);
      s.pos = Number.isFinite(video.currentTime) ? video.currentTime : -1;
      s.dur = Number.isFinite(video.duration) ? video.duration : -1;
      s.paused = !!video.paused;
      s.muted = !!video.muted && video.volume === 0;
      s.ended = !!video.ended;
      s.rs = video.readyState;
      if (phase === "sample" && video.paused && video.currentTime === 0 && !s.ad) {
        const tap = tapTarget(video);
        if (tap) s.tap = tap;
      }
    }
    browser.runtime.sendMessage({ kind: "sample", sample: s }).catch(() => {});
    return { s, video };
  }

  const timer = setInterval(() => {
    if (done) return;
    const now = Date.now();
    const { s, video } = sample("sample");
    if (video && !videoSince) videoSince = now;
    const over = videoSince ? now - videoSince >= WINDOW_MS : now - started >= NO_VIDEO_GIVE_UP_MS;
    if (over || s.state === "consent") {
      done = true;
      clearInterval(timer);
      if (video) { mute(video); try { video.pause(); } catch (e) { /* gone */ } }
      sample("done");
    }
  }, 1000);
})();
