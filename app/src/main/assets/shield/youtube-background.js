// VOID HORIZON — YouTube background play (BUG-016). Not part of Horizon Shield's filtering,
// and not affected by "Off for this site". Static, reviewed file; runs in the page world at
// document_start on YouTube hosts only (manifest content_scripts, world MAIN).
//
// YouTube pauses user-started playback as soon as the page reports itself hidden (the app
// went to the background or the screen turned off). Here the page keeps seeing itself as
// visible. Nothing starts playback: pause/stop from the page, the media notification,
// headphones and audio focus still work.
(() => {
  try {
    Object.defineProperty(Document.prototype, "hidden", { configurable: true, enumerable: true, get: () => false });
    Object.defineProperty(Document.prototype, "visibilityState", { configurable: true, enumerable: true, get: () => "visible" });
  } catch (e) {
    // Leave the page's view of visibility unchanged if the engine refuses the override.
  }
  // Capture on window runs before any document listener and keeps the event from reaching them.
  window.addEventListener("visibilitychange", (event) => event.stopImmediatePropagation(), true);
})();
