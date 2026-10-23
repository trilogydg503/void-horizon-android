"""BUG-071: verify Android-only Gecko dot releases (notice pins a git commit; no desktop tarball).

The desktop path's evidence format is unchanged, so retained desktop indexes still re-verify.
"""
import textwrap

from patch_support import apply

DESKTOP_BLOCK = r'''        sums = obtain("SHA256SUMS", f"https://archive.mozilla.org/pub/firefox/releases/{release}/SHA256SUMS", 8 * 1024 * 1024)
        signatures["SHA256SUMS"] = verify_signature(gpgv, keyring, obtain("SHA256SUMS.asc", f"https://archive.mozilla.org/pub/firefox/releases/{release}/SHA256SUMS.asc", 64 * 1024),
                                                    staged("SHA256SUMS", sums), work)
        tarball = f"firefox-{release}.source.tar.xz"
        rows = [line.split() for line in sums.decode("ascii").splitlines() if line.endswith("  source/" + tarball)]
        require(len(rows) == 1 and re.fullmatch(r"[0-9a-f]{64}", rows[0][0]), "Signed SHA256SUMS lacks one source tarball entry")
        source_sha256 = rows[0][0]
        source_url = f"https://archive.mozilla.org/pub/firefox/releases/{release}/source/{tarball}"
        source_signature = obtain(tarball + ".asc", source_url + ".asc", 64 * 1024)
        engine = {"url": source_url, "sha256_from_signed_sums": source_sha256, "downloaded": False}
        if engine_source:
            path = output / tarball if offline else work / tarball
            if offline or engine_file:
                if engine_file and not offline:
                    # A local copy is only data: it must match the signed SUMS and its own signature.
                    require(engine_file.resolve().is_relative_to(logs) and engine_file.is_file() and not engine_file.is_symlink() and
                            engine_file.stat().st_size <= SOURCE_COMPRESSED_LIMIT, "Local source tarball must be a bounded file under logs")
                    os.link(engine_file, path)  # the original survives a failed run
                require(path.is_file() and not path.is_symlink(), "Retained source tarball missing")
                sha = hashlib.sha256()
                with path.open("rb") as handle:
                    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                        sha.update(chunk)
                actual = sha.hexdigest()
            else:
                actual = fetch_to_file(source_url, path, SOURCE_COMPRESSED_LIMIT, HOSTS, deadline=3600)
            require(actual == source_sha256, "Source tarball differs from signed SHA256SUMS")
            signatures[tarball] = verify_signature(gpgv, keyring, source_signature, path, work)
            primary = "mobile/android/geckoview/src/main/java/"
            wanted = {source_suffix(n): digest(read_member(sources, n)) for n in members if n.endswith((".java", ".kt"))}
            # Classes without published source: generated AIDL interfaces need their .aidl input in the tree.
            aidl = {"mobile/android/geckoview/src/main/aidl/" + p[:-len(".java")] + ".aidl": p for p in java["missing_paths"]}
            scan, found, seen = scan_source(path, release, wanted, frozenset(aidl))
            states, locations = {}, {}
            for suffix, expected in wanted.items():
                same = sorted(t for t, h in found.get(suffix, []) if h == expected)
                states[suffix] = "MATCH" if same else "DIFFERENT" if suffix in found else "MISSING"
                if same:
                    where = primary if primary + suffix in same else same[0][:-len(suffix)]
                    locations[where] = locations.get(where, 0) + 1
            engine.update({"downloaded": True, "bytes": path.stat().st_size, "scan": scan,
                           "sources_jar_vs_tarball": {s: sum(v == s for v in states.values()) for s in ("MATCH", "DIFFERENT", "MISSING")},
                           "match_locations": dict(sorted(locations.items())),
                           "different": sorted(n for n, v in states.items() if v == "DIFFERENT")[:500],
                           "not_in_tarball": sorted(n for n, v in states.items() if v == "MISSING")[:500],
                           "generated_classes_with_aidl_input": sorted(aidl[n] for n in seen),
                           "generated_classes_without_tree_input": sorted(p for n, p in aidl.items() if n not in seen)})
'''

ANDROID_ENGINE = '''        # BUG-071: Android-only dot releases (e.g. FIREFOX-ANDROID_158_0_2_BUILD1) have no desktop
        # SHA256SUMS or source tarball on archive.mozilla.org. Record that instead of failing.
        engine = {"published": False, "downloaded": False, "git_commit": git_commit, "git_tree": tree,
                  "reason": "Android-only release: Mozilla publishes no desktop SHA256SUMS or source tarball; "
                            "the source is the mapped git commit tree (not downloaded)"}
        if desktop:
'''

apply([("tools/release/gecko_provenance.py", [
    ('''def release_from_tag(tag):
    match = re.fullmatch(r"FIREFOX_(\\d+(?:_\\d+)+)_BUILD(\\d+)", tag)
    require(match is not None, "Unreviewed Firefox release tag: " + tag)
    return match[1].replace("_", ".")
''', '''def release_from_tag(tag):
    match = re.fullmatch(r"FIREFOX(?:-ANDROID)?_(\\d+(?:_\\d+)+)_BUILD(\\d+)", tag)
    require(match is not None, "Unreviewed Firefox release tag: " + tag)
    return match[1].replace("_", ".")


def build_tag(tags, notice_ref, git_commit):
    """hg tag to cross-check on GitHub: the notice's own tag, or, when the notice pins the exact
    commit (Android-only dot releases), the changeset's build tag (desktop preferred)."""
    if notice_ref.startswith("FIREFOX_"):
        require(notice_ref in tags, "hg changeset lacks the notice tag")
        return notice_ref
    require(notice_ref == git_commit, "Notice commit differs from the hg changeset's git commit")
    builds = sorted(t for t in tags if re.fullmatch(r"FIREFOX(?:-ANDROID)?_\\d+(?:_\\d+)+_BUILD\\d+", t))
    require(bool(builds), "hg changeset has no release build tag")
    return ([t for t in builds if t.startswith("FIREFOX_")] or builds)[-1]
'''),
    ('''tree/(FIREFOX_[0-9_]+_BUILD\\d+)/mobile/android/geckoview", gecko["notice_source"])''',
     '''tree/(FIREFOX_[0-9_]+_BUILD\\d+|[0-9a-f]{40})/mobile/android/geckoview", gecko["notice_source"])'''),
    ('''    commit, gecko, tag, local, aar = plan(inventory, expected_hash, cache)
    rev, version, release = gecko["scm_revision"], gecko["version"], release_from_tag(tag)
''', '''    commit, gecko, notice_ref, local, aar = plan(inventory, expected_hash, cache)
    rev, version = gecko["scm_revision"], gecko["version"]
'''),
    ('''        require(hg.get("node") == rev and hg.get("phase") == "public" and tag in hg.get("tags", []) and
                isinstance(git_commit, str) and re.fullmatch(r"[0-9a-f]{40}", git_commit), "hg revision/tag/git mapping not confirmed")
''', '''        require(hg.get("node") == rev and hg.get("phase") == "public" and
                isinstance(git_commit, str) and re.fullmatch(r"[0-9a-f]{40}", git_commit), "hg revision/tag/git mapping not confirmed")
        tag = build_tag(hg.get("tags", []), notice_ref, git_commit)
        release, desktop = release_from_tag(tag), tag.startswith("FIREFOX_")
        require(desktop or not engine_source, "Android-only Gecko release: no signed desktop source tarball exists; omit --engine-source")
'''),
    ('''        key = obtain("KEY", f"https://archive.mozilla.org/pub/firefox/releases/{release}/KEY", 256 * 1024)
''', '''        # The KEY file is only transport for the pinned key; Android-only releases use the base release's copy.
        key_release = release if desktop else release.split(".")[0] + ".0"
        key = obtain("KEY", f"https://archive.mozilla.org/pub/firefox/releases/{key_release}/KEY", 256 * 1024)
'''),
    (DESKTOP_BLOCK, ANDROID_ENGINE + textwrap.indent(DESKTOP_BLOCK, "    ")),
    ('''            "geckoview": {"version": version, "aar_sha256": gecko["aar_sha256"], "pom_scm_revision": rev, "notice_tag": tag},
''', '''            "geckoview": {"version": version, "aar_sha256": gecko["aar_sha256"], "pom_scm_revision": rev, "notice_tag": tag,
                          **({} if notice_ref == tag else {"notice_reference": notice_ref})},
'''),
])])
