// YouTube Y2: "Remove YouTube video ads", its own Shield setting (owner decision 2026-10-31,
// after desktop BUG-128: on by default on Android, where signed-in playback was owner-confirmed).
//
// The MAIN-world scriptlets Shield registers are uBO's YouTube player-data rules only:
// engine-info.json scriptletHosts lists the YouTube hosts (plus the debug fixture host), and
// youtube-ads.test.mjs keeps it that way. So the setting decides whether any are registered.
// EasyList/EasyPrivacy rules and uBO's YouTube network and cosmetic rules are not affected.

export const DEFAULT_YOUTUBE_ADS = true;

/** The app's INIT value; an older app that sends nothing gets the default. */
export function youtubeAdsSetting(value) {
  if (value === undefined) return DEFAULT_YOUTUBE_ADS;
  if (typeof value !== "boolean") throw new Error("invalid YouTube video-ad setting");
  return value;
}

/** Hosts that get registered scriptlets: all of them, or none while the setting is off. */
export const scriptletHostsFor = (hosts, removeYouTubeAds) => (removeYouTubeAds ? hosts : []);
