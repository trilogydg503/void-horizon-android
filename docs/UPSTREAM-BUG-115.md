# Draft upstream report — refused new window keeps private browsing alive (BUG-115)

Draft for the owner to file at <https://bugzilla.mozilla.org/> (Product: GeckoView, Component: General).
Not filed by an agent: filing is outward-facing and uses the owner's account. Nothing below is private data.

**Status:** **filed by the owner 2026-12-07 as Mozilla
[Bug 2102464](https://bugzilla.mozilla.org/show_bug.cgi?id=2102464)**, with the videos and step screenshots below.
The app keeps its workaround until a fixed GeckoView is verified on the phone.

## Summary

GeckoView: refusing a page's new window from a private session (onLoadRequest deny, or onNewSession
completing with null) keeps private browsing data alive after the last private session closes.

## Environment

- GeckoView (arm64-v8a) on a Pixel 9a, Android 17 (SDK 37). Reproduced on two builds:
  - 161.0.20261118180411 (161.0): found 2026-12-01 by automated tests.
  - 161.0.20261130185826 (161.0.1): the attached screenshots (2026-12-02) and video (2026-12-07).
- Embedder: an Android browser using `GeckoSessionSettings.usePrivateMode(true)` sessions.

## Steps

1. Open a private `GeckoSession`. Load a page that sets a cookie and `localStorage` for its origin.
2. In that session, load a page whose button (user gesture) calls `window.open(url, "_blank")`.
3. In the embedder, refuse the window, either way:
   - `NavigationDelegate.onLoadRequest` returns `GeckoResult.deny()` for the `TARGET_WINDOW_NEW` request; or
   - `NavigationDelegate.onNewSession` returns a `GeckoResult` completed with `null`.
   `window.open` returns `null` in the page, as expected.
4. Close every private session (`GeckoSession.close()`).
5. Open a new private session and load the first page again.

## Expected

The cookie and `localStorage` are gone: the last private context exited.

## Actual

The new private session still sees the cookie and `localStorage` from step 1, also after waiting 5 s,
until the app process ends.

## Controls (same build, same steps)

- No new window requested: data cleared.
- The window allowed (a real session returned from `onNewSession`), then closed: data cleared.
- The window allowed, and its first navigation cancelled by a WebExtension `webRequest` listener, then
  the session closed: data cleared.

## Video and screenshots (attach) — 2026-12-07, preferred

Recorded 2026-12-07 on the phone with GeckoView 161.0.20261130185826, kept locally in `logs\bug115-video2\`
(git-ignored, not committed). Self-explaining demo pages (each screen names its step; step 4 shows the result in a
red or green box), one origin (`http://localhost:8730`). As on 2026-12-02, a temporary debug build had the app's
workaround off (private `intent:` window refused, `onNewSession` completing with null) and private-tab
`FLAG_SECURE` off so the screen can be recorded; neither change was committed. Same app, same steps for both runs,
each in a fresh app process.

- `bug115-bug.mp4` (29 s, 1.7 MB): **Run A**, the window is refused. Step 2: `window.open()` returned `null`;
  step 4: **"Data from step 1 is STILL HERE · cookie = secret · localStorage = secret"**.
- `bug115-control.mp4` (29 s, 1.1 MB): **Run B (control)**, no window requested. Step 4: **"Data from step 1 is gone
  (as expected) · cookie = empty · localStorage = empty"**.
- Step screenshots: `bug-1-private-tab-stores-secret.png`, `bug-2-new-window-refused.png`,
  `bug-3-all-private-tabs-closed.png`, `bug-4-new-private-tab-reads-data.png`; control:
  `control-1-…`, `control-2-no-new-window.png`, `control-3-…`, `control-4-new-private-tab-reads-data.png`.

## Screenshots, first set (superseded by the set above)

Taken 2026-12-02 on the phone, fixture pages only, kept locally in `logs\bug115-screens\` (git-ignored, not
committed). A temporary debug build had the app's workaround switched off (window refused, `onNewSession`
completing with null) and private-tab `FLAG_SECURE` off so screenshots work; neither change was committed.

- `bug-1-private-tab-stores-secret.png`: step 1, the private page stores `secret`.
- `bug-2-page-opens-app-link-window.png`: step 2–3, the page's `window.open` to an `intent:` address is
  refused; `window.open` returned `null`.
- `bug-3-all-private-tabs-closed.png`: step 4, no private tab open (5 s wait).
- `bug-4-new-private-tab-reads-key.png`: step 5, **actual**: `cookie=secret storage=secret`.
- `control-1-…`, `control-4-new-private-tab-reads-key.png`: no window requested: `cookie=empty storage=empty`.
- `fixed-*.png`: the same steps with the embedder workaround: `cookie=empty storage=empty`.

## Possible cause (not verified in Gecko)

`GeckoViewNavigation.createContentWindowInFrame` returns `null` on refusal without cancelling the
pending `openWindowInfo`; its sibling `createContentWindow` calls `aOpenWindowInfo.cancel()` when the
promise rejects. A browsing context prepared for the refused window may stay counted as a private
context, so `last-pb-context-exited` never fires.

## Embedder workaround

Return a throwaway private session for windows the app would refuse (deny every navigation in it,
close it once it has started), instead of refusing.
