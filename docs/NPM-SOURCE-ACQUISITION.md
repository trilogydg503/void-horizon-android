# Pinned npm upstream source acquisition

2026-10-18. Host-only continuation of [release preparation](RELEASE-PREPARATION.md).
Six upstream repository archives have been acquired from GitHub URLs containing
the declared full commit IDs. All archives remain local under ignored logs;
nothing was extracted, installed, executed, published or added to the browser.

## Inputs and retained evidence

The trusted input inventory is `logs/source-provenance/4d59f85-inventory.json`,
SHA-256 `d935b0b55d4ecd2807cf7cf37707fa5d3fec2d6c1257007bc26005f75b07f133`.
It binds the committed `4d59f85` lockfile, npm SHA-512 tarballs and separately
reconciled version metadata. The new helper rechecks all 17 selected packages
against that committed lock and integrity-verified npm cache before fetching.

Final archives and `source-index.json` are in
`logs/source-provenance/npm-upstream-reviewed-4d59f85/`. The completion index
SHA-256 is `a7cc6f539b3366172db067b4f7f602b55ed9631ca6e67c78e353243ec8b4ce0e`.
It records every regular file's path, size and hash; licence/build-input files;
unfollowed links; package manifests/build recipes; source comparisons and gaps.
An offline repeat with the trusted index hash reproduced the full index exactly.
Collector/tests/documentation: `56fc5dd`; BUG-059 validation correction: `e6fd6e6`.
The index binds dependency inputs at `4d59f85`; these later tooling commits are
recorded here separately and do not change the retained archive/index bytes.

The six archives total **17,438,699 bytes** and contain **1,030 regular files**,
including **36 licence files** and **172 selected build-input records**. Those
licence/build records cover the retained repository trees, including packages
outside this app's dependency set; they are not counts of shipped components.

| Repository | Declared commit | Archive SHA-256 |
| --- | --- | --- |
| evanw/esbuild | `609683d892977362a0f99026cb74b96263d728a9` | `04cb2d38fb6af093577aa8bf174add7286099b65ef7854480cbbb8ff061cef1f` |
| ghostery/adblocker | `c18718adc33e82a086d996d0b0f75deb3d01745a` | `57c73e650f360c0849fc108d9a650a8aaa75ee34a0645c5debd6f46a08f68ec9` |
| ghostery/url-parser | `d866962e2d65f03fc461425801b603d905cb4bbc` | `cd6734ecad22ab6e226325c7e2321bd6bf5b70d65c09ee47def50c9e4e80cfc1` |
| mozilla/webextension-polyfill | `1649d84ad93c6ebb7225a3db44e96c33e6bbb4a7` | `bbd67713ead1cb7164ef2f18ab64de9468f2afc6c78ac53bb3dab7ea3044d8ca` |
| remusao/mono | `27c72bf6f12f8e500b19509eef5eb14445e6e2d5` | `f27b86211ecb77df7b32a6d2a0cb8b2337747fd7444eac7bcfff96958b0d6931` |
| remusao/tldts | `3ac3c4cd3161b0e56383ff93c23a79a7e5e91508` | `4f62c37ab1d3cfaa19aac80df76805805515792ca01dfa3c8018d439b8919776` |

## What matches and what remains unproven

- **17/17** source package manifests match the published name/version and pinned
  licence declaration: MPL-2.0 or MIT. Declared monorepo directories are honored;
  missing/ambiguous manifests remain explicit gaps instead of guessed matches.
- **16/16** licence files present in the published npm tarballs are byte-identical
  to files retained in the upstream trees. `@esbuild/win32-x64` has no separate
  licence file in its tarball; its MIT manifest and esbuild's MIT root licence are
  retained. The internal xxhash MIT attribution is also retained.
- **25** raw/embedded source-content comparisons match byte for byte in the two
  tldts packages (12 + 13 package/content checks, with shared source paths counted
  per package). No compared existing source file differs.
- **116** package/source-map references resolve to regular repository files.
  References without embedded content establish file presence only. They do not
  establish that the compiled JavaScript corresponds to that source.
- **56** embedded source-content checks name generated JavaScript absent from the
  repository trees: 49 across Ghostery's five adblocker packages, 6 url-parser,
  and 1 webextension-polyfill. These are recorded as `MISSING`, not source matches.
  The trees retain their original TypeScript/JavaScript and build configurations.
  Generated JavaScript and the Windows esbuild native binary have **not** been
  rebuilt or proven reproducible from these archives.

The build review retains esbuild's Go module/sums, version/compiler files and
Makefile; Ghostery and remusao workspace/package manifests, TypeScript/Rollup
configuration and available locks; and Mozilla's manifest/Gruntfile. Recipes are
data in the report: no install, postinstall, test or build script was executed.
The esbuild browser-fixture symlink points within its tree and is recorded without
following it. No source link or upstream script can read the owner's filesystem.

This is GitHub HTTPS evidence at declared commit URLs with locally pinned archive
hashes. Git object/tree reconstruction and commit-signature verification were
**NOT RUN**. Archives omit Git history and submodule/LFS content is not separately
resolved. No claim of a complete corresponding-source offer follows from this
acquisition. Full Gecko/native sources, Maven sources, upstream build-tool closure,
reproducible package outputs and owner distribution decisions remain separate work.

## Commands and protections

PowerShell from the project root, using the Python available on the host:

```powershell
python tools\release\acquire_npm_sources.py logs\source-provenance\4d59f85-inventory.json --inventory-sha256 d935b0b55d4ecd2807cf7cf37707fa5d3fec2d6c1257007bc26005f75b07f133 --output-directory logs\source-provenance\npm-upstream-reviewed-4d59f85
python tools\release\acquire_npm_sources.py logs\source-provenance\4d59f85-inventory.json --inventory-sha256 d935b0b55d4ecd2807cf7cf37707fa5d3fec2d6c1257007bc26005f75b07f133 --output-directory logs\source-provenance\npm-upstream-reviewed-4d59f85 --verify-offline --source-index-sha256 a7cc6f539b3366172db067b4f7f602b55ed9631ca6e67c78e353243ec8b4ce0e
python -m unittest discover -s tools\release -p "test*.py"
```

Acquisition requires a new output directory; the first command above now refuses
the retained folder. Choose a new logs folder for another acquisition. The second
command is read-only and requires the trusted completion-index hash as well as
the input-inventory hash. It never connects to the network.

Only acquisition uses `https://codeload.github.com/OWNER/REPO/tar.gz/FULL_SHA`.
No cookies, credentials, proxies or redirects are used. Requests have a 20-second
socket timeout and a checked 120-second total deadline; a pending socket read can
add up to its timeout. Each archive is bounded to 64 MiB compressed, 256 MiB for
the expanded TAR stream including metadata, 32 MiB per member and 100,000 members.
Paths, commit-root names, duplicate members, link targets and gzip CRC/footer are
checked without extraction. Devices, FIFOs, sparse files and escaping links fail.
All responses are inspected before output creation; the completion index is
written last. Failed writes may leave an incomplete folder without that marker.
Existing evidence is never overwritten.

**automated PASS:** 29 new acquisition/link regressions; 75/75 release-tooling tests
overall. They cover trusted-hash/lock drift, unsafe identities/paths/links, member
and expansion bounds, gzip corruption, timeout/HTTP failure, source-map resolution,
manifest ambiguity, licence/source differences, offline tampering and output
preservation. The existing lint/64 JVM tests/debug build baseline also passed.
Final review caught **BUG-059** in the new tool: hard-link target text was checked
before normalization. Two synthetic escaping targets reproduced it; the committed
Python patch normalizes both link kinds and the new regressions pass. No hard
links occur in the six acquired archives; the full offline index remains identical.
**NOT RUN:** upstream builds, release signing/R8/runtime or new phone scenarios.
Phone check only: Pixel 9a / Android 17 / SDK 37, USB charging, battery 80%.

Next independent slice: acquire/reconcile bounded Maven source artifacts and map
the pinned Gecko SCM revision to the full engine source/build provenance. Keep
the signing, Play-services retention and source-offer owner gates in
[RELEASE-PLAN.md](RELEASE-PLAN.md) open.
