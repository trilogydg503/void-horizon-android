// Canary probe mute guard (canary build type only; app/src/canary). Runs in the page's own
// world at document_start on YouTube, before the page's scripts: every media element stays
// muted at volume 0, and play() mutes before it starts. This keeps the canary silent even if
// the page unmutes, and makes the page's own play() a muted one, which Gecko's autoplay policy
// allows without a user gesture. Test-only; never in debug or release builds.
"use strict";

(() => {
  const proto = HTMLMediaElement.prototype;
  const muted = Object.getOwnPropertyDescriptor(proto, "muted");
  const volume = Object.getOwnPropertyDescriptor(proto, "volume");
  const play = proto.play;
  const silence = (el) => {
    muted.set.call(el, true);
    volume.set.call(el, 0);
  };
  Object.defineProperty(proto, "muted", {
    configurable: true,
    enumerable: muted.enumerable,
    get() { return muted.get.call(this); },
    set() { silence(this); },
  });
  Object.defineProperty(proto, "volume", {
    configurable: true,
    enumerable: volume.enumerable,
    get() { return volume.get.call(this); },
    set() { volume.set.call(this, 0); },
  });
  proto.play = function () {
    silence(this);
    return play.call(this);
  };
})();
