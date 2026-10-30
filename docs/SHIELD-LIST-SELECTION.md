# Horizon Shield list selection — Slice 7c

Shield panel → Protection level → **Enabled filter lists** offers EasyList,
EasyPrivacy and Fanboy’s Annoyance List. At least one of EasyList/EasyPrivacy must
stay enabled. The uBlock YouTube subset stays included and updates with the app.

- Disabled lists are neither used nor downloaded. Enabling Fanboy makes Strict
  available; Fanboy is used/downloaded only in Strict. Disabling it while Strict
  is active switches to Balanced. Enabling it again does not automatically select Strict.
- Changes apply to future requests without reloading pages or stopping playback.
  Reload deliberately to apply cosmetics and filtering to an already loaded page.
- Selection is global, saved with the normal Shield level after an applied result.
  Private tabs use it and show read-only controls; they cannot change the saved selection.
- Each active list combination and level has separate update/rollback records.
  Switching recipes selects its validated download or bundled engine. An older
  download containing a disabled list cannot become active through rollback.
  Turning a list off retains its old cache for a later explicit re-enable.
- No dependency, endpoint, permission, list input or licence is added. Gecko’s own
  protection is separate and is unaffected by these Horizon Shield controls.

## Implementation

`ListSelection` validates the fixed choices. `ShieldController` sends them in INIT,
before READY permits navigation. `background.js` loads only the selected recipe;
it never first activates a default engine containing a disabled list. Strict failure
falls back to Balanced with the same enabled core lists; failure of that recipe
leaves startup gated with the existing error choice.

`build.mjs` generates four additional binaries per build variant: EasyList-only
and EasyPrivacy-only, each Balanced/Strict, always with the reviewed uBO subset.
The default two binaries remain byte-identical. This trades APK storage for bounded
offline startup without parsing full lists on the phone. Only the selected binary
is loaded. The four additional main recipes total 15,798,796 serialized bytes;
the debug APK measured 223,944,335 bytes (uncompressed inputs and APK sizes differ).
All generated recipes are digest-pinned and checked with relevant list
block canaries plus all allowed-content canaries. Disabled-list block canaries are
excluded deliberately; all existing canaries remain for the default recipes.

`updates.js` scopes stored records by level and list selection, and fetches only
the recipe’s approved sources. BUG-084 also requires the bundled SHA-256 and
canaries at startup and bundled rollback, preventing a valid different binary
from masquerading as the selected recipe.

## Verification

Windows commands from the project root (JDK and SDK as in README):

```powershell
python tools\patches\slice7c-list-selection.py
python tools\patches\slice7c-android-controls.py
python tools\patches\slice7c-fixtures.py
python tools\patches\slice7c-labels.py
Push-Location tools\shield
npm run build
npm test
Pop-Location
.\gradlew.bat lintDebug testDebugUnitTest assembleDebug
python -m unittest discover -s tools\release -p "test_*.py"
python tools\release\run_phone_suite.py --output logs\phone-NEW
```

`ListSelectionTest` checks panel constraints, Strict disable, saved INIT after a
Shield background restart, private controls, updates/rollback and live fixture
playback. The fixture uses exact pinned rules `/advertising/banners/*$image`
(EasyList), `/a8c-analytics.js` (EasyPrivacy), and `1-popupally-pro-code.js`
(Fanboy). `verify_list_selection.py` checks five request scenarios, three exact
download plans and playback ticks/no page reload. It runs in the full phone suite.
Host regressions reject missing controls, unexpected blocked-request arrivals,
disabled downloads, page reloads and extra media pauses.

BUG-085 adds an androidTest-only guard for the owner’s two level/list-choice keys.
Before any Activity it stores a verified digest-bound recovery copy, then selects
the explicit Balanced/all-core-lists suite baseline. Run-end restoration preserves
key absence as well as values. An interrupted run retains its original copy for
the next completed run; a corrupt copy is refused and retained. Synthetic guard
tests use a separate preference namespace and cache file. Existing explicit staged
Strict restart tests keep their deliberate between-process setting.

Pixel 9a / Android 17 SDK 37: focused 4/4 plus selection audit, guard 4/4; final
full3 **201/201 + 21/21 audits + restart 1/1/audit PASS**, protected profile hashes
and original choices restored. The media observation is 6 seconds (BUG-086) to
span at least two 2-second fixture ticks before Stop; audit requirements are kept.
Host 155/155, JVM 92/92, Shield 17 legacy + 63 node tests, lint/build and all six
merged-release recipes PASS. First two incomplete/failed gates are retained in
HANDOFF and Bug Tracker. Implementation `b5cabe5`, test fix `22220bb`.
This is debug-app behavior; personal release 0.1.5 is unchanged. Real-site breakage,
TalkBack announcements and audible continuity remain owner checks.
