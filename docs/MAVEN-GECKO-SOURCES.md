# Maven source JARs and Gecko engine provenance

2026-10-19. Host-only continuation of [release preparation](RELEASE-PREPARATION.md)
after the [npm acquisition](NPM-SOURCE-ACQUISITION.md). Evidence stays under ignored
`logs/`; nothing was extracted, compiled, executed, installed, signed or published.
No app, dependency, notice asset, profile or browser network behavior changed.

Both tools start from the same trusted input as the npm step: the committed `4d59f85`
inventory `logs/source-provenance/4d59f85-inventory.json`, SHA-256
`d935b0b55d4ecd2807cf7cf37707fa5d3fec2d6c1257007bc26005f75b07f133`. They re-check
it against the committed notices and the cached Gradle build inputs before any fetch.
The app's dependencies have not changed since `4d59f85`.

## Update 2026-10-23: shipped engine 158.0.2 (Android-only security release)

Codex's `05a1696` moved GeckoView to **158.0.20261021001945** (Firefox for Android
158.0.2, "ensure OneCRL bundle is loaded at init"). A fresh HEAD inventory
`logs/source-provenance/036832e-inventory.json`, SHA-256
`f755a06561df34620e107214a847c1b7099ae6adce0d617947e9e6b11096b18b`, binds it.
After BUG-071 the tool verifies Android-only releases:

| Check | Result |
| --- | --- |
| POM revision | hg `e4ce606692cd81e6898547e2edd7c552fefcbb04`, public, tags `FIREFOX-ANDROID_158_0_2_BUILD1`/`_RELEASE` |
| Mapping | hg `git_commit`, lando hg2git and GitHub `refs/tags/FIREFOX-ANDROID_158_0_2_BUILD1` all name `08d23041955657e661eef22c8fdc967735300233` — the commit the in-app notice links |
| Mozilla signatures (pinned key) | **4/4**: POM, module, sources JAR, the cached shipped AAR |
| AAR classes → sources JAR | 316 of 329 declared source files at exact paths (13 generated, as before) |
| Signed source tarball | **not published**: Mozilla has no desktop SHA256SUMS/source tarball for Android-only dot releases; `--engine-source` is refused. The source is the git commit tree (not downloaded) |

Maven reconciliation against the new inventory is unchanged (72 modules, 4,498/4,830
exact paths). The 158.0 desktop evidence below still re-verifies byte-for-byte.

## Gecko: from the POM revision to Mozilla-signed source

`tools/release/gecko_provenance.py` turns the inventory's open question ("friendly
tag mapping and full engine source unverified") into checked evidence:

| Check | Result |
| --- | --- |
| hg `json-rev` for POM revision `eb9a6e3a736802c8e080a76c44dc81f409d99d54` | public changeset; tags include `FIREFOX_158_0_BUILD2` (the notices' tag) and `FIREFOX-ANDROID_158_0_RELEASE`; `git_commit` field |
| Mozilla `lando.moz.tools` hg2git | same git commit `3c71aeacdb296402e41fb2084b13e797d1770642` |
| GitHub `mozilla-firefox/firefox` `refs/tags/FIREFOX_158_0_BUILD2` | points directly at that commit (tree `97cd3d3e…`); commit message matches the hg changeset; GitHub reports the commit unsigned |
| GeckoView POM / `.module` on maven.mozilla.org | byte-identical to Gradle's cached build inputs |
| Mozilla PGP signatures (`gpgv`, pinned key) | **6/6 verified**: POM, module, sources JAR, the **cached shipped AAR**, release `SHA256SUMS`, source tarball |
| Signed `SHA256SUMS` → `source/firefox-158.0.source.tar.xz` | `fc77f7801d7580a600af683cc367e261eb1ec74647e84a91b4a1e3c1dd5aa2bb`, 814,889,676 bytes, matches |
| Tarball `sourcestamp.txt` | build ID `20261007201254` (= the shipped GeckoView version) and the same hg revision |
| AAR classes → published GeckoView sources JAR | 316 of 329 declared source files present by exact path; the 13 others are generated (12 AIDL interfaces, `BuildConfig`) |
| Sources JAR → signed source tree | **314 of 317** Java files byte-identical, **0 different**; 169 under `mobile/android/geckoview`, 145 bundled WebRTC/media Java elsewhere in the tree; 3 build-generated files absent (`GeckoChildProcessServices`, `XPCOMError`, `CrashReport`) |
| AIDL inputs | all 12 generated interfaces have their `.aidl` file in the signed tree |

**Signing key pin.** Primary `14F2 6682 D091 6CDD 81E3 7B6D 61B7 B526 D98F 0353`,
signing subkey `827E 6586 0867 9618 CD34 9F93 678E 455D 7676 7AA3`, both taken from
Mozilla's security blog post of 2026-08-10, not from the downloaded KEY file. That post
announced a subkey rotation; the KEY file marks the 2025 subkey revoked on 2026-08-06.
GeckoView 158 is signed with the new subkey. The tool accepts only that primary and
subkey and fails on BADSIG/ERRSIG/expired/revoked keys or an unreviewed hash. A future
rotation fails closed until the pin is reviewed against a Mozilla announcement. `gpgv`
runs with an isolated, disposable home and keyring inside ignored logs; the user's
GnuPG data is never read or written.

**What this does not prove.** The native libraries and `omni.ja` in the AAR are not
rebuilt, so binary reproducibility from this source is unproven. Only the published
Java sources are compared file by file with the tree; the rest of the tarball is
bounded, path-checked and hashed as one signed archive. GitHub's git tree is not
recomputed from the tarball. This is provenance evidence, not a distribution or
legal approval; the GPL/source-offer decision stays with the owner.

## Maven: source JARs reconciled with the shipped binaries

`tools/release/acquire_maven_sources.py` classifies all **122** modules:

| State | Count | Meaning |
| --- | --- | --- |
| Binary reconciled | 72 | Source JAR acquired and compared |
| Empty binary | 12 | `-ktx`/legacy/placeholder artifacts with no classes (e.g. Guava's `listenablefuture 9999.0-empty…`); checksum only |
| Metadata only | 30 | Kotlin-multiplatform root modules; their code ships in the `-android`/`-jvm` variants above |
| Version platform | 3 | BOMs, no code |
| Proprietary | 4 | Play-services client libraries; no source assumed (owner gate) |
| Engine | 1 | GeckoView, covered above |

For every reconciled module: the source JAR's SHA-1 equals the repository's sidecar
(and SHA-256 where published; 60/72 also publish it), and the **cached shipped binary's
SHA-1 equals the repository's sidecar** for that exact artifact. For Kotlin-multiplatform
files Gradle caches under a metadata name (e.g. `ui.aar`); the tool takes the
repository file name and declared SHA-256 from the cached Gradle module metadata.

Correspondence uses each shipped class file's `SourceFile` attribute (parsed with a
bounded reader; no class is loaded): **4,830** declared source files, **4,498** found at
their exact package path, **254** by file name only (kotlinx-coroutines and Kotlin
stdlib directories do not mirror packages), **43** are Kotlin inline copies naming
another library's file, and **35** are absent. The absent ones are generated or
vendored code: AIDL/Parcelizer output in `androidx.core` (9) and emoji2's
repackaged FlatBuffers classes (26). 64 modules match completely by path.

Signatures: 60 source JARs ship `.asc` files, retained and hashed but **not verified**
(no signer key is pinned). 12 older androidx artifacts publish no signature. Checksum
sidecars come from the same HTTPS server, so they bind identity, not authorship.
Source JARs are not complete corresponding source and do not prove the binaries were
built from them.

## Retained evidence

| Folder (under `logs/source-provenance/`) | Content | Completion index SHA-256 |
| --- | --- | --- |
| `maven-sources-reviewed-4d59f85/` | 349 files, 13,807,314 bytes: 72 source JARs, sidecars, 60 signatures | `fa9214c222aa854c2b008948b8e43057b760eed6b7780cd4291a57173a58f75f` |
| `gecko-provenance-reviewed-158.0/` | 17 files, 816,231,781 bytes incl. the signed source tarball | `6a9217b1223c714088426e626cf1f072d679312c9d97c84990ecff0f2952a9c3` |
| `maven-sources-reviewed-036832e/` | same 72 source JARs, HEAD inventory | `2afc42e213120ef4b0de77f0746511f88e31320aee8c60e5732248cfc50da1c5` |
| `gecko-provenance-reviewed-158.0.2/` | shipped engine; no tarball exists | `f10916f4ec721ad8e3f6b0a542f6a1030b631c7b24f149ea52d91d837d77fe28` |

## Commands and protections

PowerShell from the project root. Acquisition needs a new output folder; the
`--verify-offline` forms never connect to the network and need the trusted index hash.

```powershell
python tools\release\acquire_maven_sources.py logs\source-provenance\4d59f85-inventory.json --inventory-sha256 d935b0b55d4ecd2807cf7cf37707fa5d3fec2d6c1257007bc26005f75b07f133 --output-directory logs\source-provenance\maven-sources-new
python tools\release\acquire_maven_sources.py logs\source-provenance\4d59f85-inventory.json --inventory-sha256 d935b0b55d4ecd2807cf7cf37707fa5d3fec2d6c1257007bc26005f75b07f133 --output-directory logs\source-provenance\maven-sources-reviewed-4d59f85 --verify-offline --index-sha256 fa9214c222aa854c2b008948b8e43057b760eed6b7780cd4291a57173a58f75f
python tools\release\gecko_provenance.py logs\source-provenance\4d59f85-inventory.json --inventory-sha256 d935b0b55d4ecd2807cf7cf37707fa5d3fec2d6c1257007bc26005f75b07f133 --output-directory logs\source-provenance\gecko-new --engine-source
python tools\release\gecko_provenance.py logs\source-provenance\4d59f85-inventory.json --inventory-sha256 d935b0b55d4ecd2807cf7cf37707fa5d3fec2d6c1257007bc26005f75b07f133 --output-directory logs\source-provenance\gecko-provenance-reviewed-158.0 --engine-source --verify-offline --index-sha256 6a9217b1223c714088426e626cf1f072d679312c9d97c84990ecff0f2952a9c3
python -m unittest discover -s tools\release -p "test*.py"
```

Omit `--engine-source` to skip the ~815 MB tarball. `--engine-source-file PATH` (under
logs) verifies an already-downloaded copy instead; it is accepted only if it matches the
signed SHA256SUMS and its own signature. `gpgv` defaults to Git for Windows'
`C:\Program Files\Git\usr\bin\gpgv.exe`; pass `--gpgv` otherwise.

Network: `tools/release/upstream_fetch.py` allows only `dl.google.com`,
`repo.maven.apache.org` (Maven) and `hg.mozilla.org`, `hg-edge.mozilla.org`,
`lando.moz.tools`, `api.github.com`, `maven.mozilla.org`, `archive.mozilla.org`
(Gecko). HTTPS only, no proxies/credentials/cookies, no query strings; the only
redirect allowed is hg.mozilla.org → hg-edge.mozilla.org on the same path. Responses
are bounded (source JAR 32 MiB, Maven total 512 MiB, tarball 1 GiB with an 8 GiB
expansion and 1,000,000-member bound) with 20/30-second socket timeouts and total
deadlines. ZIP entries are name-, duplicate-, link- and CRC-checked without extraction;
tar members are streamed, root- and path-checked, links recorded but never followed.
All evidence is checked before output is created and the completion index is written
last. This is host research traffic only; the browser gains no endpoint.

Tools, tests and this guide: `ed78a41`.

**automated PASS:** 22 new regressions (`test_maven_gecko_sources.py`), 98/98 release
tooling tests overall, including a real-crypto check with Mozilla's signed GeckoView
POM (valid passes, one flipped byte fails; skipped after the subkey's 2028-08-05
expiry). Both final indexes re-verified offline byte-for-byte; a one-byte tamper of a
retained source JAR copy is refused. **NOT RUN:** engine or library rebuilds, Maven
signature verification, release signing/R8/runtime, phone scenarios (none apply).
