# Installing VOID HORIZON on another Android device

This is the how-to for putting the **daily VOID HORIZON app** on any of your own
phones or tablets (for example the Pixel 10 next to the Pixel 9a). It covers a
first install, updates later on, and what to do when something goes wrong.

Scope: your own devices only. Don't post the APK on a public link or share it
with other people. Before any wider sharing, read the notes in
[`docs/PERSONAL-APK.md`](docs/PERSONAL-APK.md) first. The guide for other people comes with the public version 1.0:
[`docs/PUBLIC-RELEASE.md`](docs/PUBLIC-RELEASE.md).

## What you are installing

| | |
| --- | --- |
| App name on the phone | **VOID HORIZON** |
| Package | `com.voidhorizon.browser` (the daily release app) |
| Not this one | `com.voidhorizon.browser.debug` ("Void Horizon Debug") is the test app. Leave it off devices you only browse on. |
| File | `logs\personal-release\Void-Horizon-<version>-arm64.apk` in this repository on the PC. Use the highest version number. |
| Needs | An **ARM64** phone or tablet with **Android 8.0 or later**. Every Pixel from the Pixel 3 onward qualifies. |
| Tested on | Pixel 9a and Pixel 10, both Android 17 |

The APK is roughly 220 MB. `logs\` is never committed to Git, so the file only
exists on this PC. To make it again, run the build and signing steps in
`docs/PERSONAL-APK.md`.

**Every device has its own profile.** Tabs, history, bookmarks, Shield settings
and site exceptions stay on the device they were made on. There is no account or
cloud sync, by design. See [Moving bookmarks](#moving-bookmarks-between-devices).

## Step 0: check the file (optional, 10 seconds)

Each release lists its SHA-256 in `docs/PERSONAL-APK.md` (search for the version,
for example `Personal release 0.1.18`). Compare it with the file:

```powershell
cd "C:\void horizon android"
Get-FileHash "logs\personal-release\Void-Horizon-0.1.18-arm64.apk" -Algorithm SHA256
```

If the hash matches the one in the doc, the file is the release that was tested.

---

## Method A: over USB from the PC (recommended)

This is the method used on the Pixel 10 on 2026-12-16. It needs USB debugging,
and it gives clear error messages.

### A1. Turn on USB debugging on the new device (one time only)

1. **Settings → About phone →** tap **Build number** seven times. Enter your PIN
   if asked. You'll see "You are now a developer".
2. **Settings → System → Developer options →** turn on **USB debugging**.
3. Plug the phone into the PC and unlock it.
4. When the phone asks **"Allow USB debugging?"**, tick **Always allow from this
   computer** and tap **Allow**.

### A2. Choose the device

Plain `adb` isn't on PATH on this PC, so the commands below call it by its
full path. Paste the whole block into PowerShell:

```powershell
cd "C:\void horizon android"
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
python tools\device\phone.py --list
$env:ANDROID_SERIAL = python tools\device\phone.py --phone "Pixel 10"
& $adb shell getprop ro.product.model
& $adb shell getprop ro.build.version.release
& $adb shell getprop ro.product.cpu.abi
```

Put the model you want to install on in the fourth line. Several phones can be plugged in at the same
time; every later `adb` command in this window goes only to the one you named.

| The list shows | What to do |
| --- | --- |
| your model with `device` | Ready. `cpu.abi` should say `arm64-v8a`. |
| `unauthorized` | Unlock the phone and tap **Allow** on the USB debugging prompt. |
| `offline` | Run `& $adb kill-server` then `& $adb start-server`. If it's still offline, unplug and replug the cable. |
| nothing | Check the cable (some only charge), unlock the phone, and confirm USB debugging is on. |
| two phones of the same model | Run `& $adb devices -l`, copy the right serial (the first column) and set `$env:ANDROID_SERIAL = "<serial>"`. |

### A3. Install

Change the version number to the newest file:

```powershell
& $adb install -r "logs\personal-release\Void-Horizon-0.1.18-arm64.apk"
```

A good result ends with `Success`. The `-r` flag means "install over an existing
copy and keep its data". It does nothing harmful on a first install.

If **Google Play Protect** shows a prompt on the phone about an unrecognised
app, choose to install it (or "Scan app", then install). The app is signed with
your personal key and isn't from the Play Store, so this prompt is expected.

### A4. Confirm it installed

```powershell
& $adb shell dumpsys package com.voidhorizon.browser | Select-String "versionName|versionCode" | Select-Object -First 2
& $adb shell monkey -p com.voidhorizon.browser -c android.intent.category.LAUNCHER 1
```

The first line should show the version you installed. The second opens the app
on the phone.

### A5. Afterwards (optional)

USB debugging can stay on for future updates. You can also turn it off in
**Developer options** and turn it back on the next time you update.

---

## Method B: without adb (copy the file and tap it)

Use this when USB debugging isn't wanted on a device, or the PC isn't nearby.

1. **Copy the APK to the device.** Choose one:
   - **USB file transfer:** plug in, choose **File transfer** in the phone's USB
     notification, then copy the APK into the phone's `Download` folder in
     Windows Explorer.
   - **Quick Share** from the PC or from another of your phones.
   - Avoid public cloud links. A private copy in your own storage is fine.
2. On the device, open **Files** (Files by Google) → **Downloads** and tap
   `Void-Horizon-<version>-arm64.apk`.
3. Android says the app (Files) isn't allowed to install apps. Tap
   **Settings**, turn on **Allow from this source**, then go back.
4. Tap **Install**. Answer the Play Protect prompt as in step A3.
5. Optional: switch **Allow from this source** off again
   (**Settings → Apps → Special app access → Install unknown apps → Files**).
6. Delete the APK from `Download` afterwards to free the space.

---

## First run on the new device

- The app starts with an empty profile and **Horizon Shield on** (Balanced:
  EasyList + EasyPrivacy + uBlock filters, with the YouTube ad rules on). It
  works offline from the first launch. Switch Shield to **Strict** in the Shield
  panel if you use Strict on your other phone; settings don't copy across.
- To make it the phone's browser for links, use **Settings → Apps → Default
  apps → Browser app → VOID HORIZON**.
- Background audio uses a media notification. If Android asks for permission to
  show notifications, allow it to get playback controls on the lock screen.

## Updating a device later

Every new daily release has to be installed on **each device separately**.
Nothing updates by itself.

1. Take the newest `Void-Horizon-<version>-arm64.apk`.
2. Install it **over** the existing app: Method A (`adb install -r …`) or
   Method B (tap the file and choose **Update**).
3. Tabs, bookmarks and settings stay in place.

**Never uninstall to fix an update problem.** Uninstalling deletes that device's
whole profile. See the troubleshooting table first.

## Moving bookmarks between devices

On the old device, use **Tools → Bookmarks → Export…** and save the file. Copy
it to the new device, then use **Tools → Bookmarks → Import…** there. The import
shows a preview and skips duplicates. Open tabs and history don't move.

## Troubleshooting

| Message | Meaning | Fix |
| --- | --- | --- |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` / "App not installed as package conflicts" | The copy on the device was signed with a **different key** | **Don't uninstall.** Every daily build uses the same personal key, so this shouldn't happen. Stop and investigate first. |
| `INSTALL_FAILED_VERSION_DOWNGRADE` | The device already has a newer version | Use the newest APK. Nothing is wrong. |
| `INSTALL_FAILED_NO_MATCHING_ABIS` | The device isn't ARM64 (an old 32-bit phone) | Not supported. |
| `INSTALL_FAILED_INSUFFICIENT_STORAGE` | Not enough free space | Free up about 1 GB and try again. |
| `adb` prints `more than one device/emulator` | Several devices are connected and none is chosen | Choose one with `--phone` as in step A2. |
| Play Protect: "Blocked by Play Protect" | It doesn't recognise the app | Tap **More details → Install anyway**. |

## Never do this

- Never copy the signing key folder (`%USERPROFILE%\.void-horizon-android-signing`)
  to a phone or alongside the APK. Only the APK file goes to devices. Keep the
  encrypted offline backup of that folder: without the key, no update can be
  installed over the existing app on any device.
- Never install the **debug** APK (`app-debug.apk`) as a daily browser. It's the
  test app. Automated test runs use its profile and swap its tabs in and out.
- Don't use `adb uninstall`, **Clear storage** or **Clear cache** on
  VOID HORIZON unless you really want to lose that device's profile.

## Install log

| Date | Device | Android | Version | How | Result |
| --- | --- | --- | --- | --- | --- |
| 2026-10-23 onward | Pixel 9a | 17 (now) | 0.1.0 → 0.1.18 | Method A | Daily app, every version in `docs/PERSONAL-APK.md`. 0.1.18 **owner-confirmed PASS** 2026-12-16 |
| 2026-12-16 | Pixel 10 | 17 (SDK 37) | 0.1.18 (code 19) | Method A | First install. `Success`, installed hash matches, cold start 206 ms, `Shield active` (Balanced, 156,660 rules), no crash in the app log. **Owner-confirmed PASS** the same day: "all working well" |
| 2026-12-21 | Pixel 9a | 17 (SDK 37) | 0.1.18 → 0.1.19 (code 20) | Method A | Update. `Success`, profile kept, installed hash matches, cold start 215 ms, `Shield active` (Strict, 211,020 rules), no crash in the app log. **Owner-confirmed PASS** the same day |
| 2026-12-21 | Pixel 10 | 17 (SDK 37) | 0.1.18 → 0.1.19 (code 20) | Method A | Update. `Success`, profile kept, installed hash matches, cold start 216 ms, `Shield active` (Strict, 210,243 rules), no crash in the app log. Owner checks open |
| 2026-12-26 | Pixel 9a | 17 (SDK 37) | 0.1.19 → 0.1.20 (code 21) | Method A | Update. `Success`, profile kept, installed hash matches, cold start 199 ms, `Shield active` (Strict, 212,618 rules), no crash in the app log. **Owner-confirmed PASS** the same day |
| 2026-12-26 | Pixel 10 | 17 (SDK 37) | 0.1.19 → 0.1.20 (code 21) | Method A | Update. `Success`, profile kept, installed hash matches, cold start 179 ms, `Shield active` (Strict, 211,922 rules), no crash in the app log. **Owner-confirmed PASS** the same day |
