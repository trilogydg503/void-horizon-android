# Links and shared text from other apps

Phase 3 slice (2026-10-14). VOID HORIZON can open web links from other apps (**Open with**,
or tapping a link if you choose VOID HORIZON when Android asks) and receive text from
Android's **Share** sheet. It never makes itself the default browser. That stays a
phone setting for the owner.

## Behavior

| Arrives as | What happens |
| --- | --- |
| `VIEW` with an `http`/`https` link | A **new normal tab** opens and loads it through the address rules. HTTPS-first, `.onion`/`.i2p` get the separate-network notice and are never searched, credentials in the address are dropped. The first request waits for Horizon Shield and the stored-permission check, like every first navigation. |
| `SEND` `text/plain` | A **new normal tab** shows "Link shared from another app" (the first http(s) link in the text) or "Text shared from another app", with **Open** / **Search** and **Dismiss**. **Nothing is loaded or sent anywhere until you tap.** |
| Anything else | Ignored: other schemes (`file:`, `content:`, `javascript:`, `intent:`, `data:` …), other types, `SEND_MULTIPLE`, empty or oversized input. |

- Never opens in a private tab, never replaces the page you are on, and other tabs keep
  playing (Audio is King). Pending camera/mic/location prompts of the previous tab are
  cancelled, as with any tab switch.
- At the tab limit (32), the current tab shows a notice and nothing opens.
- A relaunch from Recents repeats Android's original launch intent and is ignored
  (`FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY`), as is a recreated Activity.
- The app does not auto-play anything a link opens beyond Gecko's normal media policy, the
  same as a typed address.

## Boundary

- `MainActivity` is the only exported component (launcher + the two filters). The filters
  are a convenience, not the security check, because an explicit intent can reach an exported
  activity without matching them. `browser/IncomingLinks` re-checks everything. It reads only
  the data URI (`VIEW`) or `EXTRA_TEXT` (`SEND`). Every other extra, the clip data,
  component, selector and flags (except "launched from Recents") are ignored. Reading
  extras is wrapped, because a hostile Bundle can throw while unparcelling.
- Bounds: links ≤ 16 KiB with no whitespace, control or bidi characters. Shared text ≤ 4
  KiB, with bidi/control characters removed and whitespace collapsed. At most 2 KiB is shown.
- Shared text is shown as plain text in trusted UI, never as markup. Page content cannot
  reach this path.
- `singleTask`: a link arriving while the app runs goes to the existing instance
  (`onNewIntent`); a cold start handles it in `onCreate`.

## Verification

Commands (fixture servers as in README, ports 8711/8712 mapped):

```powershell
Get-Date -Format o | Set-Content -Encoding utf8 "logs\incoming-start.txt"
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.IncomingLinksTest"
python tools\fixtures\verify_incoming_links.py --since-file logs\incoming-start.txt
```

Real Android routing (agent-run, 2026-10-14): `adb shell am start -a android.intent.action.VIEW
-c android.intent.category.BROWSABLE -d "http://localhost:8711/cold.html?run=…" <package>`. Run
it warm (delivered to the running instance), after `am kill` (task reused), and with
`-f 0x10008000` (new task, `onCreate`). Also `am start -a android.intent.action.SEND -t
text/plain --es android.intent.extra.TEXT "…"`. Audit each with
`verify_incoming_links.py --opened <run> --never <run>`. Manual runs add real tabs and History
entries to the profile: back up `files/profile/session.json` with `run-as` first, and
restore it afterwards.
