# Local source and build-input bundle

2026-10-18. This prepares a local engineering artifact while release signing
and distribution decisions in `RELEASE-PLAN.md` remain pending. It does not create
a release APK/AAB, publish files, change the app or add an app endpoint.

## Included and verified

`tools/release/source_bundle.py` reads an explicit Git commit, never the working
tree, and builds a ZIP beneath ignored `logs/`. Each included file has a size and
SHA-256 in `SOURCE-INDEX.json`. ZIP order, timestamps, permissions and storage mode
are normalized, so the same commit and input caches produce identical bytes.
Existing identical output is a no-op; different output is refused. Source modes
are normalized to regular 0644 files; this bundle targets Windows x64.

| Content | Validation |
| --- | --- |
| Committed sources, build scripts, wrapper/catalog, artwork, docs, notices and prepared Shield assets | Git objects; private/untracked/modified working-tree files are not read; sensitive/generated paths, symlinks/submodules and case collisions rejected |
| EasyList/EasyPrivacy snapshots and uBO inputs | Every committed SOURCES.json SHA-256 checked; uBO's exact mirror commit (resources) and uAssets commit (filter files) retained |
| npm runtime packages plus Windows x64 esbuild build packages | 17 published tarballs from the existing npm cache; lockfile SHA-512, tarball name/version and safe regular-file layout checked |
| GeckoView provenance | Cached POM/module included; cached AAR size/SHA-256 checked against resolved module metadata; catalog and notice versions reconciled |
| Component/notices index | npm identity/licences/source links, filter versions and uBO pointer reconciled against offline notices; all notice components indexed |

Gecko's exact source revision comes from its POM's SCM record. The index retains
the notice's friendly Firefox tag too, with **tag-to-SCM mapping not independently
verified**. Matching local module metadata is not a separate remote signature check.

## Scope still missing

This is **not a complete corresponding-source offer or release distribution**.
The full Gecko source, original source repositories omitted by published npm
packages (for example Ghostery's TypeScript), and Maven source/binary archives
are not bundled. Pinned versions, available source pointers and missing-source
scope are retained in the index. Proprietary Play services client binaries are
not copied. Node/npm, JDK, Android SDK and the Gradle distribution are external
prerequisites too.

Live phone-cached lists are not the committed baseline and are not collected.
Profiles, signing keys, APKs, local configuration, logs and npm credentials are
excluded. No change to licence policy or the in-app source-offer wording is implied.
The existing GPL/source-offer and Play-services decisions remain open before distribution.

[`RELEASE-PREPARATION.md`](RELEASE-PREPARATION.md) now expands the acquisition plan
to 17 exact npm commit declarations and every resolved Maven component, with
integrity-reconciled registry metadata and explicit remaining source gaps. It
does not turn this build-input bundle into a complete corresponding-source offer.

## Build and verify (PowerShell, project root)

First resolve ordinary project dependencies with the existing setup/build workflow;
the bundle command itself performs no downloads or package installs. npm's cache
must contain the lockfile tarballs; Gradle's cache must contain the pinned Gecko
POM/module/AAR. A missing or corrupt input aborts before publication.

```powershell
python tools\release\source_bundle.py build --ref HEAD --output logs\source-inputs\candidate.zip
python tools\release\source_bundle.py verify logs\source-inputs\candidate.zip --against-git
```

Check `$LASTEXITCODE` after each command. `--ref` selects a **committed snapshot**,
which can intentionally precede the checkout. Working edits are neither included
nor changed. Default Windows caches are `$HOME\AppData\Local\npm-cache` and
`$HOME\.gradle\caches\modules-2\files-2.1`; pass `--npm-cache` / `--gradle-cache`
for other layouts. No global Git/npm configuration changes. `--against-git` also
compares all archived project-file hashes/paths against the recorded local commit.

Internal hashes detect inconsistent/corrupt contents; they do not authenticate
an archive from someone else. Keep the printed whole-archive SHA-256 in a trusted
record and compare it before extraction/execution. The rebuild command requires it.

## Offline Shield rebuild

Windows x64 Node/npm must already be installed. The helper locates npm's JS CLI
beside Node; `--node` / `--npm-cli` support other installations. It invokes Node
directly without building shell commands from paths.

```powershell
python tools\release\rebuild_source_bundle.py logs\source-inputs\candidate.zip --sha256 <trusted-sha256-from-build-output> --work logs\source-inputs\candidate-rebuild
```

Replace the angle-bracket placeholder before running. The work folder must be
new and beneath project `logs/`; existing folders are preserved and refused.
After verifying the whole ZIP and supplied digest, the helper:

1. Extracts validated regular files into that new folder.
2. Seeds a fresh npm cache from the included tarballs, offline.
3. Runs `npm ci --offline --ignore-scripts`, with audit/funding/update checks off
   and empty local user/global npm configurations. No package lifecycle installer runs.
4. Runs the committed Shield build in the extracted project. The pinned Windows
   esbuild native package is already present; no installer download is needed.
5. Compares every main/debug Shield file and the generated YouTube subset against
   the archive file set/hashes, then runs engine and Node regressions.
6. Writes `rebuild-result.json` and command output under the scratch folder.
   Failure retains evidence; the tool performs no recursive cleanup or owner-data recovery.

This builds/tests only the extracted copy. It does not invoke Gradle, install or
start the phone app, change phone settings or touch the live profile. It proves
the Shield portion can be regenerated; it does not prove a reproducible APK,
full upstream-source coverage or release/R8 acceptance.

## Verification

```powershell
python -m unittest discover -s tools\release -p "test_source_bundle.py"
python -m unittest discover -s tools\release -p "test_*.py"
```

Tests use synthetic caches and disposable Git repositories under ignored logs.
They cover determinism, corrupted npm/Gecko/filter bytes, tarball identity, stale
notices, ZIP tampering/unindexed entries, unsafe/case-colliding paths, output
preservation, trusted-hash mismatch, existing rebuild-folder refusal, and exclusion
of modified/untracked owner bytes. The existing release-policy tests add merged
manifest/backup checks from `RELEASE-PLAN.md`.

2026-10-18 preparation: **17 source-bundle tests + 7 release-policy tests PASS**.
An offline rebuild of the `25db62f` prototype reproduced all **15** Shield files
byte-for-byte; **17** engine checks and **30** Node tests PASS, Node **v24.19.0**,
npm **11.17.0**. The initial sandbox run was **BLOCKED/environment** (`EPERM`
creating npm directories); the same offline commands in a new host-side scratch
folder passed. No product defect or new dependency was identified.

Final artifact: `logs/source-inputs/void-horizon-build-inputs-dd948ee-win32-x64.zip`
from implementation commit `dd948ee16774544e97a0bf40648d1e5f0e6e3888`,
27,223,523 bytes, 464 indexed files plus the index. Trusted SHA-256:
`85574566c3b8ae9c6e1e48439f5f506969624f091a0ea243549cf4b596f95f44`.
Repeated generation was identical; against-Git verification and a separate offline
rebuild passed with the same **15/15** file matches, **17** engine checks and
**30** Node tests. The exact commands/report path are retained in HANDOFF §4.
This final result record is a later docs commit, outside the archived snapshot.

The later [npm source acquisition](NPM-SOURCE-ACQUISITION.md) retains six upstream
repository archives separately under ignored logs. It records matching manifests,
licences, raw source and unresolved compiled-output correspondence. Those archives
are not retroactively included in the bundle above; full Gecko/Maven sources and
the distribution/source-offer decisions remain open.
