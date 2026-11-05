// VOID HORIZON — YouTube background play (BUG-016). Not part of Horizon Shield's filtering,
// and not affected by "Off for this site". Static, reviewed file; runs in the page world at
// document_start on YouTube hosts only (manifest content_scripts, world MAIN).
//
// YouTube pauses user-started playback as soon as the page reports itself hidden (the app
// went to the background or the screen turned off). Here the page keeps seeing itself as
// visible. Nothing starts playback: pause/stop from the page, the media notification,
// headphones and audio focus still work.
(() => {
  // Capture the engine's real visibility before applying the page-facing override.
  const realHidden = Object.getOwnPropertyDescriptor(Document.prototype, "hidden")?.get;
  try {
    Object.defineProperty(Document.prototype, "hidden", { configurable: true, enumerable: true, get: () => false });
    Object.defineProperty(Document.prototype, "visibilityState", { configurable: true, enumerable: true, get: () => "visible" });
  } catch (e) {
    // Leave the page's view of visibility unchanged if the engine refuses the override.
  }
  // Capture on window runs before any document listener and keeps the event from reaching them.
  window.addEventListener("visibilitychange", (event) => event.stopImmediatePropagation(), true);

  // BUG-105: mobile YouTube separately pauses autonav after 30 minutes without input.
  // A naturally completed background video is a handoff within user-started playback.
  // Refresh only that idle guard through the site's existing event. Its autoplay switch,
  // Cancel, scroll/dialog guards and navigation still belong to the site. No play/click,
  // polling, network request or native bridge is added.
  const played = new WeakSet();
  document.addEventListener("playing", (event) => {
    if (event.isTrusted && event.target instanceof HTMLVideoElement) played.add(event.target);
  }, true);
  for (const type of ["pause", "emptied", "abort"]) {
    document.addEventListener(type, (event) => {
      if (event.target instanceof HTMLVideoElement && !event.target.ended) played.delete(event.target);
    }, true);
  }
  document.addEventListener("ended", (event) => {
    const video = event.target;
    if (!event.isTrusted || !(video instanceof HTMLVideoElement) || !played.has(video)) return;
    played.delete(video);
    if (!video.ended || !Number.isFinite(video.duration) || video.duration <= 0 ||
        video.currentTime < video.duration - 0.5 || !realHidden?.call(document)) return;
    window.dispatchEvent(new Event("user-activity"));
  }, true);
})();
