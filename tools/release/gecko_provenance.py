"""Map the pinned GeckoView POM SCM revision to Mozilla's release tags, git commit and signed sources.

Host-only provenance evidence under ignored logs. Mozilla PGP signatures are verified
with gpgv against a pinned key in an isolated, disposable keyring/home. Nothing is
extracted, built or executed. This is not reproducible-build or distribution approval.
"""
import argparse
import base64
import hashlib
import json
import lzma
import os
import posixpath
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

from acquire_maven_sources import binary_classes, correspondence, read_member, zip_members
from source_bundle import ROOT, cached_file, digest, gecko_inputs, json_bytes, publish, require, snapshot, validate_inputs
from upstream_fetch import fetch, fetch_to_file

HOSTS = {"hg.mozilla.org", "hg-edge.mozilla.org", "lando.moz.tools", "api.github.com", "maven.mozilla.org", "archive.mozilla.org"}
REDIRECTS = {"hg.mozilla.org": "hg-edge.mozilla.org"}
# Out-of-band anchor: Mozilla security blog, 2026-08-10 "Updated GPG key for signing Firefox and
# Thunderbird releases". A future subkey rotation fails closed until this pin is reviewed.
PRIMARY = "14F26682D0916CDD81E37B6D61B7B526D98F0353"
SUBKEY = "827E658608679618CD349F93678E455D76767AA3"
KEY_SOURCE = "https://blog.mozilla.org/security/2026/08/10/updated-gpg-key-for-signing-firefox-and-thunderbird-releases/"
HASHES = {"8": "SHA256", "9": "SHA384", "10": "SHA512"}
MAVEN = "https://maven.mozilla.org/maven2/org/mozilla/geckoview/geckoview-arm64-v8a/"
INDEX = "gecko-provenance-index.json"
AAR_EXPANDED_LIMIT = 1024 * 1024 * 1024
SOURCE_COMPRESSED_LIMIT = 1024 * 1024 * 1024
SOURCE_EXPANDED_LIMIT = 8 * 1024 * 1024 * 1024
SOURCE_MEMBER_LIMIT = 1_000_000
SOURCE_FILE_LIMIT = 256 * 1024 * 1024


def default_gpgv():
    found = shutil.which("gpgv")
    git = Path(r"C:\Program Files\Git\usr\bin\gpgv.exe")
    return Path(found) if found else git


def dearmor(text):
    match = re.search(r"-----BEGIN PGP PUBLIC KEY BLOCK-----\r?\n(.*?)-----END PGP PUBLIC KEY BLOCK-----", text, re.S)
    require(match is not None, "Mozilla KEY file has no public key block")
    lines = match[1].splitlines()
    body = lines[lines.index("") + 1:] if "" in lines else lines
    return base64.b64decode("".join(line.strip() for line in body if line.strip() and not line.startswith("=")), validate=True)


def verify_signature(gpgv, keyring, signature, data_path, work):
    """gpgv in an isolated home; only the pinned primary key and signing subkey are accepted."""
    # Git for Windows' gpgv reads "C:\..." as a resource URL: run inside [work] with relative paths.
    label = data_path.name
    home = Path(tempfile.mkdtemp(prefix="gpgv-", dir=work))
    (home / "detached.asc").write_bytes(signature)
    if data_path.resolve().parent != work.resolve():
        try:
            os.link(data_path, home / "data")  # read-only use; avoids copying large inputs
        except OSError:
            shutil.copyfile(data_path, home / "data")
        data_path = home / "data"
    relative = lambda p: "./" + p.resolve().relative_to(work.resolve()).as_posix()
    result = subprocess.run([str(gpgv), "--homedir", relative(home), "--status-fd", "1", "--keyring", relative(keyring),
                             relative(home / "detached.asc"), relative(data_path)],
                            cwd=work, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600, check=False)
    statuses = [line.split()[1:] for line in result.stdout.decode("utf-8", errors="replace").splitlines() if line.startswith("[GNUPG:] ")]
    kinds = {s[0] for s in statuses if s}
    require(result.returncode == 0 and "GOODSIG" in kinds and not kinds & {"BADSIG", "ERRSIG", "EXPSIG", "EXPKEYSIG", "REVKEYSIG", "NO_PUBKEY"},
            "Mozilla signature did not verify: " + label)
    valid = [s for s in statuses if s and s[0] == "VALIDSIG"]
    require(len(valid) == 1 and len(valid[0]) >= 11, "Missing VALIDSIG status")
    fields = valid[0]
    require(fields[1] == SUBKEY and fields[10] == PRIMARY, "Signature is not from the pinned Mozilla release key/subkey")
    require(fields[8] in HASHES, "Unreviewed signature hash algorithm")
    shutil.rmtree(home)
    return {"verified": True, "signing_subkey": fields[1], "primary_key": fields[10], "created": fields[2], "hash": HASHES[fields[8]]}


def release_from_tag(tag):
    match = re.fullmatch(r"FIREFOX(?:-ANDROID)?_(\d+(?:_\d+)+)_BUILD(\d+)", tag)
    require(match is not None, "Unreviewed Firefox release tag: " + tag)
    return match[1].replace("_", ".")


def build_tag(tags, notice_ref, git_commit):
    """hg tag to cross-check on GitHub: the notice's own tag, or, when the notice pins the exact
    commit (Android-only dot releases), the changeset's build tag (desktop preferred)."""
    if notice_ref.startswith("FIREFOX_"):
        require(notice_ref in tags, "hg changeset lacks the notice tag")
        return notice_ref
    require(notice_ref == git_commit, "Notice commit differs from the hg changeset's git commit")
    builds = sorted(t for t in tags if re.fullmatch(r"FIREFOX(?:-ANDROID)?_\d+(?:_\d+)+_BUILD\d+", t))
    require(bool(builds), "hg changeset has no release build tag")
    return ([t for t in builds if t.startswith("FIREFOX_")] or builds)[-1]


def plan(inventory_path, expected_hash, cache):
    require(re.fullmatch(r"[0-9a-f]{64}", expected_hash or ""), "Trusted inventory SHA-256 required")
    require(inventory_path.stat().st_size <= 8 * 1024 * 1024, "Inventory exceeds bound")
    data = inventory_path.read_bytes()
    require(digest(data) == expected_hash, "Inventory hash differs from trusted value")
    inventory = json.loads(data)
    require(inventory["schema"] == 1 and re.fullmatch(r"[0-9a-f]{40}", inventory["project_commit"]), "Invalid inventory identity")
    commit, files = snapshot(ROOT, inventory["project_commit"])
    _, _, notices = validate_inputs(files)
    _, gecko = gecko_inputs(files, cache, notices)
    trusted = inventory["gecko"]
    require(all(gecko[k] == trusted[k] for k in ("version", "scm_revision", "aar_sha256", "aar_size", "notice_source")),
            "Cached Gecko inputs differ from trusted inventory")
    match = re.fullmatch(r"https://github\.com/mozilla-firefox/firefox/tree/(FIREFOX_[0-9_]+_BUILD\d+|[0-9a-f]{40})/mobile/android/geckoview", gecko["notice_source"])
    require(match is not None, "Unreviewed Gecko notice source")
    folder = cache / "org.mozilla.geckoview/geckoview-arm64-v8a" / gecko["version"]
    local = {"pom": cached_file(folder, ".pom"), "module": cached_file(folder, ".module")}
    aar = next(p for p in folder.glob("*/*.aar"))
    require(digest(aar.read_bytes()) == gecko["aar_sha256"], "Cached AAR hash differs")
    return commit, gecko, match[1], local, aar


def source_suffix(jar_path):
    """Sources-JAR path as a tree suffix; bundled third-party Java is stored under a java/ prefix."""
    return jar_path[len("java/"):] if jar_path.startswith("java/") else jar_path


def scan_source(path, release, wanted, present=frozenset()):
    """Stream the xz TAR: bounds, root and sourcestamp; {suffix: [(tree path, sha256)]} for every
    file ending in a [wanted] suffix (any directory), and which [present] paths exist."""
    root = f"firefox-{release}/"
    by_name = {}
    for suffix in wanted:
        by_name.setdefault(posixpath.basename(suffix), []).append(suffix)
    found, seen, stamp, count, total, links = {}, set(), None, 0, 0, 0
    with lzma.open(path) as stream, tarfile.open(fileobj=stream, mode="r|") as tar:
        for member in tar:
            count += 1
            require(count <= SOURCE_MEMBER_LIMIT, "Too many source archive members")
            name = member.name
            if name == "." and member.isdir():
                continue  # Mozilla's tarball starts with a "." directory entry
            require(name.startswith(root) or name + "/" == root, "Source archive root differs: " + name[:80])
            require(".." not in name.split("/") and not name.startswith("/") and "\\" not in name, "Unsafe source archive path")
            require(member.isfile() or member.isdir() or member.issym() or member.islnk(), "Unsupported source archive member")
            if member.issym() or member.islnk():
                # Recorded only; never followed or extracted.
                target = posixpath.normpath(posixpath.join(posixpath.dirname(name), member.linkname) if member.issym() else member.linkname)
                require(not member.linkname.startswith("/") and target.startswith(root), "Source archive link escapes root: " + name[:80])
                links += 1
            require(0 <= member.size <= SOURCE_FILE_LIMIT, "Source archive member exceeds bound")
            total += member.size
            require(total <= SOURCE_EXPANDED_LIMIT, "Source archive expands beyond bound")
            relative = name[len(root):]
            if member.isfile() and relative in present:
                seen.add(relative)
            matches = [s for s in by_name.get(posixpath.basename(relative), []) if relative == s or relative.endswith("/" + s)]
            if member.isfile() and (matches or relative == "sourcestamp.txt"):
                content = tar.extractfile(member).read()
                if relative == "sourcestamp.txt":
                    stamp = content.decode("utf-8", errors="replace").strip()
                for suffix in matches:
                    found.setdefault(suffix, []).append((relative, digest(content)))
            if count % 10000 == 0:
                tar.members = []  # stream mode: do not retain every header
    return {"root": root, "members": count, "links_not_followed": links, "expanded_bytes": total, "sourcestamp": stamp}, found, seen


def run(inventory, expected_hash, output, cache, gpgv, offline=False, index_sha256=None, engine_source=False, engine_file=None):
    logs = (ROOT / "logs").resolve()
    require(output.resolve().is_relative_to(logs) and output.resolve() != logs, "Output must be under project logs")
    require(output.is_dir() if offline else not output.exists(), "Use a new output directory, or --verify-offline for existing evidence")
    if offline:
        index = output / INDEX
        require(not index.is_symlink() and index.stat().st_size <= 8 * 1024 * 1024, "Unsafe/oversized index")
        require(re.fullmatch(r"[0-9a-f]{64}", index_sha256 or "") and digest(index.read_bytes()) == index_sha256,
                "Trusted index SHA-256 differs or is missing")
    require(gpgv.is_file(), "gpgv not found; pass --gpgv")
    require(engine_file is None or (engine_source and not offline), "--engine-source-file needs --engine-source (acquisition mode)")
    commit, gecko, notice_ref, local, aar = plan(inventory, expected_hash, cache)
    rev, version = gecko["scm_revision"], gecko["version"]
    payload = {}
    work = Path(tempfile.mkdtemp(prefix="gecko-provenance-", dir=logs))

    def obtain(name, url, limit, redirects=None):
        require(re.fullmatch(r"[A-Za-z0-9_.-]+", name), "Unsafe evidence filename")
        if offline:
            path = output / name
            require(path.is_file() and not path.is_symlink() and path.stat().st_size <= limit, "Missing/oversized retained evidence: " + name)
            data = path.read_bytes()
        else:
            data = fetch(url, limit, HOSTS, redirects=redirects, accept="application/json" if name.endswith(".json") else "*/*")
        payload[name] = data
        return data

    def staged(name, data):
        path = work / name
        path.write_bytes(data)
        return path

    try:
        hg = json.loads(obtain("hg-json-rev.json", "https://hg.mozilla.org/releases/mozilla-release/json-rev/" + rev, 8 * 1024 * 1024, REDIRECTS))
        git_commit = hg.get("git_commit")
        require(hg.get("node") == rev and hg.get("phase") == "public" and
                isinstance(git_commit, str) and re.fullmatch(r"[0-9a-f]{40}", git_commit), "hg revision/tag/git mapping not confirmed")
        tag = build_tag(hg.get("tags", []), notice_ref, git_commit)
        release, desktop = release_from_tag(tag), tag.startswith("FIREFOX_")
        require(desktop or not engine_source, "Android-only Gecko release: no signed desktop source tarball exists; omit --engine-source")
        lando = json.loads(obtain("lando-hg2git.json", "https://lando.moz.tools/api/hg2git/firefox/" + rev, 64 * 1024))
        require(lando.get("hg_hash") == rev and lando.get("git_hash") == git_commit, "Lando hg2git mapping differs")
        ref = json.loads(obtain("github-tag-ref.json", "https://api.github.com/repos/mozilla-firefox/firefox/git/ref/tags/" + tag, 64 * 1024))
        require(ref.get("ref") == "refs/tags/" + tag and ref.get("object", {}).get("type") == "commit" and
                ref["object"].get("sha") == git_commit, "GitHub release tag does not name the mapped commit")
        git = json.loads(obtain("github-commit.json", "https://api.github.com/repos/mozilla-firefox/firefox/git/commits/" + git_commit, 256 * 1024))
        tree = git.get("tree", {}).get("sha")
        require(git.get("sha") == git_commit and isinstance(tree, str) and re.fullmatch(r"[0-9a-f]{40}", tree) and
                git.get("message", "").splitlines()[:1] == hg.get("desc", "").splitlines()[:1], "GitHub commit differs from hg changeset")

        # The KEY file is only transport for the pinned key; Android-only releases use the base release's copy.
        key_release = release if desktop else release.split(".")[0] + ".0"
        key = obtain("KEY", f"https://archive.mozilla.org/pub/firefox/releases/{key_release}/KEY", 256 * 1024)
        keyring = staged("mozilla-release-key.gpg", dearmor(key.decode("ascii", errors="strict")))
        base = MAVEN + version + "/geckoview-arm64-v8a-" + version
        signatures = {}
        for suffix, limit in ((".pom", 64 * 1024), (".module", 256 * 1024), ("-sources.jar", 64 * 1024 * 1024)):
            name = "geckoview-arm64-v8a-" + version + suffix
            data = obtain(name, base + suffix, limit)
            if suffix in (".pom", ".module"):
                require(data == local[suffix[1:]], "Published GeckoView " + suffix + " differs from the cached build input")
            signatures[name] = verify_signature(gpgv, keyring, obtain(name + ".asc", base + suffix + ".asc", 64 * 1024), staged(name, data), work)
        aar_name = "geckoview-arm64-v8a-" + version + ".aar"
        signatures[aar_name] = verify_signature(gpgv, keyring, obtain(aar_name + ".asc", base + ".aar.asc", 64 * 1024), aar, work)
        sources = payload["geckoview-arm64-v8a-" + version + "-sources.jar"]
        members = zip_members(sources)
        java = correspondence(binary_classes(aar.read_bytes(), "aar", AAR_EXPANDED_LIMIT), members)

        # BUG-071: Android-only dot releases (e.g. FIREFOX-ANDROID_158_0_2_BUILD1) have no desktop
        # SHA256SUMS or source tarball on archive.mozilla.org. Record that instead of failing.
        engine = {"published": False, "downloaded": False, "git_commit": git_commit, "git_tree": tree,
                  "reason": "Android-only release: Mozilla publishes no desktop SHA256SUMS or source tarball; "
                            "the source is the mapped git commit tree (not downloaded)"}
        if desktop:
            sums = obtain("SHA256SUMS", f"https://archive.mozilla.org/pub/firefox/releases/{release}/SHA256SUMS", 8 * 1024 * 1024)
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
        report = {
            "schema": 1, "project_commit": commit, "inventory_sha256": expected_hash,
            "geckoview": {"version": version, "aar_sha256": gecko["aar_sha256"], "pom_scm_revision": rev, "notice_tag": tag,
                          **({} if notice_ref == tag else {"notice_reference": notice_ref})},
            "mapping": {"hg_revision": rev, "hg_phase": hg["phase"], "hg_tags": sorted(hg["tags"]), "hg_pushdate": hg.get("pushdate"),
                        "git_commit": git_commit, "git_tree": tree, "agreeing_sources": ["hg.mozilla.org json-rev git_commit",
                        "lando.moz.tools hg2git", "GitHub mozilla-firefox/firefox refs/tags/" + tag],
                        "github_commit_signature": git.get("verification", {}).get("reason")},
            "signing_key": {"primary": PRIMARY, "subkey": SUBKEY, "pinned_from": KEY_SOURCE, "key_file_sha256": digest(key)},
            "signatures": signatures, "java_correspondence": java,
            "published_pom_and_module_identical_to_cache": True, "engine_source": engine,
            "evidence_boundary": "Mozilla-signed artifacts and three agreeing revision mappings. Native libraries and omni.ja "
                                 "are not rebuilt; tarball/tree identity beyond sampled Java sources and a reproducible "
                                 "engine build remain unproven. Not a distribution or legal approval.",
        }
        result = json_bytes(report)
        if offline:
            require((output / INDEX).read_bytes() == result, "Offline evidence differs from completion index")
            print("Offline Gecko evidence and completion index identical")
        else:
            output.mkdir(parents=True)
            for name, data in payload.items():
                publish(output / name, data)
            if engine_source:
                (work / tarball).rename(output / tarball)
            publish(output / INDEX, result)
        print(json.dumps({"git_commit": git_commit, "tag": tag, "signatures": len(signatures), "java": java["matched_path"],
                          "engine_source": engine.get("sources_jar_vs_tarball")}, sort_keys=True))
        print("Index SHA-256", digest(result))
        return report
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--inventory-sha256", required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    parser.add_argument("--gradle-cache", type=Path, default=Path.home() / ".gradle/caches/modules-2/files-2.1")
    parser.add_argument("--gpgv", type=Path, default=default_gpgv())
    parser.add_argument("--engine-source", action="store_true", help="Also download/verify/scan the signed Firefox source tarball (~800 MB)")
    parser.add_argument("--engine-source-file", type=Path, help="With --engine-source: verify this local copy under logs instead of downloading")
    parser.add_argument("--verify-offline", action="store_true")
    parser.add_argument("--index-sha256", help="Trusted completion-index SHA-256; required for offline verification")
    args = parser.parse_args()
    try:
        run(args.inventory, args.inventory_sha256, args.output_directory, args.gradle_cache, args.gpgv,
            args.verify_offline, args.index_sha256, args.engine_source, args.engine_source_file)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError, tarfile.TarError, lzma.LZMAError) as error:
        raise SystemExit(f"ABORT: {error}")
