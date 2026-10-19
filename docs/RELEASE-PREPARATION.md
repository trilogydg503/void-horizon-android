# Source provenance and candidate preflight

2026-10-18. Local preparation for the release plan. No application, dependency,
profile, permission, artwork or app-network change. No key or release APK/AAB was
created. Signing/build and distribution choices in `RELEASE-PLAN.md` remain gated.

## Source inventory

`tools/release/dependency_sources.py` reads an explicit committed snapshot, the
resolved release dependency report, integrity-verified npm tarballs and cached
Gecko/POM metadata. Its JSON reconciles every non-platform Maven module with
committed notices, retains source identities and lists acquisition gaps.

The current dependency inventory is **122 Maven modules**, including **3**
metadata-only version platforms. The **119** Maven notice components comprise
114 Apache, 1 MPL and 4 proprietary components. Counting platform metadata too,
the POM licences are 117 Apache + 1 MPL + 4 proprietary. BUG-058 corrects the old
handwritten tally; shipped notices already reconcile, so no app asset changed.

All **17** Windows x64 npm build inputs now have a declared exact commit, covering
six repositories. Thirteen commits are in the integrity-verified tarballs;
the other four come from separately fetched npm version metadata reconciled to
the exact lockfile name/version, tarball URL and SHA-512. These are **declared
source candidates**. The subsequent [npm acquisition](NPM-SOURCE-ACQUISITION.md)
retains all six repository archives, matching 17 manifests, 16 published licence
files and 25 source-content checks. No repository code was executed; compiled
outputs have not been reproduced from the acquired source trees.

| Public repository | Declared commit | Packages |
| --- | --- | --- |
| evanw/esbuild | `609683d892977362a0f99026cb74b96263d728a9` | 2 build-only |
| ghostery/adblocker | `c18718adc33e82a086d996d0b0f75deb3d01745a` | 5 |
| ghostery/url-parser | `d866962e2d65f03fc461425801b603d905cb4bbc` | 1 |
| mozilla/webextension-polyfill | `1649d84ad93c6ebb7225a3db44e96c33e6bbb4a7` | 1 |
| remusao/mono | `27c72bf6f12f8e500b19509eef5eb14445e6e2d5` | 6 |
| remusao/tldts | `3ac3c4cd3161b0e56383ff93c23a79a7e5e91508` | 2 |

Gecko's exact POM SCM revision is `eb9a6e3a736802c8e080a76c44dc81f409d99d54`.
**2026-10-19:** [MAVEN-GECKO-SOURCES.md](MAVEN-GECKO-SOURCES.md) maps it to git
commit `3c71aeac…` and the `FIREFOX_158_0_BUILD2` tag through three agreeing Mozilla/
GitHub sources, verifies Mozilla's signatures on the POM, module, sources JAR, the
shipped AAR, release `SHA256SUMS` and the full source tarball against a pinned key,
and finds 314 of 317 published GeckoView Java sources byte-identical in that signed
tree (3 build-generated, 0 different). The same step acquires 72 Maven source JARs
bound to the cached shipped binaries by repository checksums, with a per-class
correspondence report. A source JAR alone would not cover Gecko's native engine,
and native/`omni.ja` rebuilds remain unproven. No public source archive is assumed
for the four proprietary Play-services components.

The six npm repository archives, the Maven source JARs and the signed Gecko source
tarball are now retained with explicit correspondence gaps. The existing source
bundle is still not a complete corresponding-source offer. Source-offer
wording/distribution decisions remain open.

PowerShell, project root (check each exit status; replace `COMMITTED_REF`):

```powershell
.\gradlew.bat :app:dependencies --configuration releaseRuntimeClasspath --console=plain | Set-Content -Encoding utf8 logs\release-deps.txt
python tools\release\collect_npm_metadata.py --ref COMMITTED_REF --output-directory logs\source-provenance\registry-new
python tools\release\dependency_sources.py logs\release-deps.txt --ref COMMITTED_REF --registry-metadata logs\source-provenance\registry-new --output logs\source-provenance\inventory-new.json
```

For the inventory commands above, only the metadata collector uses the network:
HTTPS `registry.npmjs.org`, pinned
version metadata, no cookies/credentials/proxies/redirects, 20-second requests and
a 2 MiB response bound. It validates all responses before writing, refuses an
existing output folder, and writes the completion index last. This is host research
traffic; no endpoint is added to the browser. Inventory generation is offline;
omit `--registry-metadata` to report only tarball-declared commits (currently 13/17).
Existing different inventory output is refused; identical output is a no-op.

## Read-only candidate preflight

After the owner approves release signing/build and a real candidate exists,
`tools/release/candidate_preflight.py` checks:

- A supplied trusted whole-APK SHA-256 before any SDK inspection.
- `apksigner verify`, one expected SHA-256 certificate and rejection of Android
  Debug certificates. Certificate identity must come from the trusted approved key.
- Actual binary manifest package/version, min/target SDK, permissions, exports,
  startup providers, backup/cleartext/debug/test flags; binary backup resources are
  resolved by resource ID, with ambiguous/qualified selections refused.
- Every packaged main asset against the selected Git commit, plus `omni.ja`
  against the verified cached Gecko AAR. Debug fixture assets/extra overlays fail.
  The only other accepted assets are AGP's generated ART baseline-profile pair
  `assets/dexopt/baseline.prof` + `baseline.profm` (both or neither; ≤ 4 MiB each,
  ART profile magic). Minified release builds compile the libraries' profiles
  (Compose ships one; `mergeReleaseArtProfile` = 3,007 rules on 2026-10-19), so a
  real candidate contains them (BUG-060). Their content is generated, not source-bound.
  Native ABI must remain arm64-v8a and app DEX must be present.
- Presence and hashes of R8 mapping/configuration/usage files, including an R8
  compiler header and app mapping. Keep these from the same exact trusted build.

All commands use explicit executable argument lists. The helper never invokes
Gradle, a signing operation, ADB, installation or app input. Output is restricted
to ignored logs; failures do not create a PASS report or replace older reports.

Example after approval/build (replace placeholder strings before running):

```powershell
python tools\release\candidate_preflight.py "APPROVED_APK_PATH" --apk-sha256 TRUSTED_APK_SHA256 --certificate-sha256 APPROVED_CERTIFICATE_SHA256 --ref COMMITTED_REF --sdk-tools "$env:LOCALAPPDATA\Android\Sdk\build-tools\36.0.0" --java "C:\Program Files\Android\Android Studio\jbr\bin\java.exe" --r8 app\build\outputs\mapping\release --output logs\release-candidate\preflight-new.json
```

A passing report is explicitly `PREFLIGHT_PASS_DEVICE_NOT_RUN`. It binds reviewed
assets to source and records build evidence; it does not prove a reproducible APK,
Java/DEX source correspondence or linkage of R8 files to the APK by itself. Runtime
network/Shield prevention, private isolation, lifecycle/audio, accessibility, OEM
backup/transfer and performance still need the release-specific phone harness and
owner sensory acceptance in `RELEASE-PLAN.md`. Debug tests cannot certify release.

The current debug APK was inspected read-only and rejected both for its Android
Debug certificate and its debug fixture asset set. Actual SDK binary XML/resource
decoding and all three backup/transfer exclusion sections also passed integration
checks. **No real signed-release positive path or R8 execution was run.**

## Verification

```powershell
python -m unittest discover -s tools\release -p "test_*.py"
python tools\release\audit_release.py
python tools\licenses\make_notices.py logs\release-deps.txt --gecko-tag FIREFOX_158_0_BUILD2 --check
```

The metadata audit needs the release metadata tasks from `RELEASE-PLAN.md`; those
tasks do not package/sign a release. Current result: **46/46 host tests PASS**
(22 new preparation + 24 existing), merged metadata/assets PASS, notices current,
baseline lint/64 app JVM tests/debug build PASS. Tests use disposable synthetic
metadata/XML/ZIP fixtures and existing merged release metadata. Synthetic fixtures
are not real release packages or signing evidence. Phone was checked read-only
(Pixel 9a / Android 17 / SDK 37, USB powered, battery 80%); no install/test/profile
access, fixture process or mapping was needed for this host-only slice.

Final inventory: `logs/source-provenance/4d59f85-inventory.json`, 121,314 bytes,
selected commit `4d59f85`, SHA-256
`d935b0b55d4ecd2807cf7cf37707fa5d3fec2d6c1257007bc26005f75b07f133`.
Repeated offline generation was identical. Metadata completion index/raw documents
and exact commands are retained under ignored logs and recorded in HANDOFF §4.

Primary SDK references: [AAPT2 inspection](https://developer.android.com/tools/aapt2)
and [apksigner verification](https://developer.android.com/tools/apksigner).
