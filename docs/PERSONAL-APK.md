# Personal APK installation

Owner scope (2026-10-23): local installation across the owner's own devices.
Keep the existing Play-services passkey support and third-party licence notices.
There is no store upload or public distribution in this scope. Revisit source-offer
wording and source delivery before sharing outside your own devices.

The release package is `com.voidhorizon.browser`, separate from the debug app.
It starts with its own profile; there is no automatic sign-in or bookmark transfer.
Requires ARM64 Android 8.0 or later. Only the connected Pixel 9a / Android 17 is tested.

Build using Android Studio's JDK and the checked-in Gradle wrapper:

```powershell
$env:JAVA_HOME = 'C:\Program Files\Android\Android Studio\jbr'
.\gradlew.bat :app:assembleRelease
python tools\release\sign_personal_apk.py --input app\build\outputs\apk\release\app-release-unsigned.apk --output logs\personal-release\Void-Horizon-0.1.0-arm64.apk --key-directory C:\Users\Owner\.void-horizon-android-signing
```

The signing helper generates a unique key once and reuses it. It keeps the key and
generated password outside Git, with an owner-only directory ACL. Keep an encrypted
offline backup of that whole directory: losing the key prevents installing compatible
updates over the existing app. Never commit it or share it with the APK.

Transfer only the APK to another device, open it and follow Android's installation
prompt. Android may require you to allow installations from the app opening that file.
Future releases must use the same signing key and a higher version code; install over
the old app. Do not uninstall to work around an update error.

Automation checks startup, Shield prevention, memory and traffic. Audible playback
and real YouTube ad behavior retain their stated limits; automated fixture results
do not prove what every live video or audio device will do.

## First personal candidate — 2026-10-23

`logs/personal-release/Void-Horizon-0.1.0-arm64-fixed.apk`, 197,049,179 bytes.
SHA-256: `0580c1d7c12056613701f836b6925387c5ea5e09dbcfbdcbd8d93ebd866e66e9`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5`.
Installed beside debug on Pixel 9a / Android 17 SDK 37; no debug-profile migration.

Packaged manifest/assets/cert/R8 preflight PASS. The initial candidate crashed in
SnakeYAML after R8 repackaging (BUG-066); the fixed candidate retains library names.
Phone release acceptance PASS: first frames 176/158/182 ms, ready 662/664/636 ms;
7-process PSS 577,088 KB (one fixture sample). All four allowed controls arrived,
all six blocked controls had zero arrivals; UID sockets saw one approved endpoint
and zero unapproved endpoints. These samples are not general performance guarantees.
Debug measurements in `PERFORMANCE.md` use a different profile/workload.

Evidence: `logs/personal-release/preflight-fixed.json`, `phone-final2/acceptance.json`,
`release-screen.png`, `r8/` and `signature.txt`. R8 mapping belongs to this exact APK.
Full debug instrumentation results are recorded separately in HANDOFF; release
acceptance covers production rules/startup, not every debug-only test hook.
