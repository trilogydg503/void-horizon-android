"""Offline, deterministic build-input bundle from a Git commit and verified local caches.

This is a local engineering artifact, not a complete corresponding-source offer.
It never reads untracked project files, downloads, installs packages, or invokes Gradle.
"""
import argparse
import base64
import hashlib
import io
import json
import os
import re
import subprocess
import tarfile
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
LIMIT = 128 * 1024 * 1024
INDEX = "SOURCE-INDEX.json"
DENIED_PARTS = {".git", ".gradle", ".idea", ".aws", ".codex", "logs", "node_modules", "build"}
DENIED_NAMES = {"local.properties", "keystore.properties", "signing.properties", ".npmrc"}
DENIED_SUFFIXES = {".apk", ".aab", ".jks", ".keystore", ".p12", ".pfx", ".pem", ".key", ".hprof"}
ROOT_DIRS = {"app", "docs", "gradle", "spike-gecko", "spike-webview", "tools"}
ROOT_FILES = {".gitattributes", ".gitignore", "AGENTS.md", "CLAUDE.md", "README.md", "HANDOFF.md", "Bug Tracker.md",
              "INSTALL.md", "LICENSE", "build.gradle.kts", "settings.gradle.kts", "gradle.properties", "gradlew", "gradlew.bat"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def safe_name(name):
    require(name and not any(ord(c) < 32 for c in name) and "\\" not in name and ":" not in name,
            "Unsafe archive path")
    path = PurePosixPath(name)
    require(not path.is_absolute() and all(p not in {"", ".", ".."} for p in name.split("/")), "Unsafe archive path")
    for part in path.parts:
        require(part == part.rstrip(" .") and not re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?", part),
                "Windows-unsafe archive path")
    return path


def project_name(name):
    path = safe_name(name)
    require((len(path.parts) > 1 and path.parts[0] in ROOT_DIRS) or name in ROOT_FILES,
            "Unreviewed project root path")
    lower = {p.lower() for p in path.parts}
    require(not lower.intersection(DENIED_PARTS) and path.name.lower() not in DENIED_NAMES and
            not path.name.lower().startswith(".env") and path.suffix.lower() not in DENIED_SUFFIXES,
            f"Refusing private/generated tracked path: {name}")


def git(repo, *args, input_bytes=None):
    result = subprocess.run(["git", "-C", str(repo), *args], input=input_bytes,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, check=False)
    require(result.returncode == 0, "Git snapshot command failed")
    return result.stdout


def snapshot(repo, ref):
    commit = git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    require(re.fullmatch(r"[0-9a-f]{40,64}", commit), "Invalid resolved commit")
    records = []
    names = set()
    for row in git(repo, "ls-tree", "-r", "-z", commit).split(b"\0"):
        if not row:
            continue
        meta, raw_name = row.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        name = raw_name.decode("utf-8")
        project_name(name)
        require(mode in {"100644", "100755"} and kind == "blob", "Symlinks/submodules require separate review")
        require(name.casefold() not in names, "Case-colliding project paths")
        names.add(name.casefold())
        records.append((name, oid))
    require(0 < len(records) <= 5000, "Unexpected project file count")
    stream = io.BytesIO(git(repo, "cat-file", "--batch", input_bytes=("\n".join(oid for _, oid in records) + "\n").encode()))
    files = {}
    total = 0
    for name, oid in records:
        header = stream.readline().decode("ascii").strip().split()
        require(len(header) == 3 and header[:2] == [oid, "blob"], "Unexpected Git blob response")
        size = int(header[2])
        total += size
        require(0 <= size <= LIMIT and total <= LIMIT, "Project snapshot exceeds size bound")
        data = stream.read(size)
        require(len(data) == size and stream.read(1) == b"\n", "Truncated Git blob")
        files[name] = data
    return commit, files


def document(files, name):
    return json.loads(files[name].decode("utf-8-sig"))


def validate_inputs(files):
    sources = document(files, "tools/shield/lists/SOURCES.json")
    ubo = document(files, "tools/shield/lists/ubo/SOURCES.json")
    require(re.fullmatch(r"[0-9a-f]{40}", ubo["commit"]) and ubo["commit"] in ubo["source"], "Unpinned uBO mirror")
    filters = ubo.get("filters") or {}
    require(re.fullmatch(r"[0-9a-f]{40}", filters.get("commit", "")) and filters["commit"] in filters.get("source", ""),
            "Unpinned uAssets filters")
    for folder, entries in (("tools/shield/lists/", sources["lists"]), ("tools/shield/lists/ubo/", ubo["files"])):
        for item in entries:
            safe_name(item["file"])
            require(digest(files[folder + item["file"]]) == item["sha256"], "Filter provenance hash mismatch")
    for variant in ("main", "debug"):
        folder = f"app/src/{variant}/assets/shield/"
        info = document(files, folder + "engine-info.json")
        require(digest(files[folder + "engine.bin"]) == info["engineSha256"], "Shield artifact hash mismatch")
    notices = document(files, "app/src/main/assets/notices/notices.json")
    for licence in notices["licences"].values():
        if licence["text"]:
            require("app/src/main/assets/notices/" + licence["text"] in files, "Missing offline licence text")
    for name, item, _ in selected_packages(document(files, "tools/shield/package-lock.json")):
        if not item.get("dev"):
            matches = [c for c in notices["components"] if c["name"] == name]
            require(len(matches) == 1 and matches[0]["version"] == item["version"] and
                    matches[0]["licence"] == item["license"] and matches[0].get("source") ==
                    f"https://www.npmjs.com/package/{name}/v/{item['version']}", "Offline npm notice provenance mismatch")
    for item in sources["lists"]:
        require(any(c["name"] == item["title"] and c["version"] == item["version"] and
                    c.get("source") == item["url"] for c in notices["components"]), "Offline filter notice mismatch")
    require(any(c.get("source") == ubo["source"] and c["licence"] == "GPL-3.0" and
                ubo["commit"][:12] in c["version"] for c in notices["components"]), "Offline uBO source notice mismatch")
    require(any(c.get("source") == filters["source"] and c["licence"] == "GPL-3.0" and
                filters["commit"][:12] in c["version"] for c in notices["components"]), "Offline uAssets notice mismatch")
    return sources, ubo, notices


def selected_packages(lock):
    require(lock["lockfileVersion"] == 3, "Review new npm lockfile format")
    result = []
    for path, item in sorted(lock["packages"].items()):
        if not path:
            continue
        require(path.startswith("node_modules/") and "/node_modules/" not in path, "Review nested npm dependency layout")
        if item.get("os") and "win32" not in item["os"]:
            continue
        if item.get("cpu") and "x64" not in item["cpu"]:
            continue
        url = urlsplit(item["resolved"])
        require(url.scheme == "https" and url.hostname == "registry.npmjs.org" and not url.username and
                not url.password and url.port is None and not url.query and not url.fragment, "Unreviewed npm source")
        integrity = item["integrity"]
        require(integrity.startswith("sha512-"), "npm package requires SHA-512 integrity")
        expected = base64.b64decode(integrity[7:], validate=True)
        require(len(expected) == 64, "Invalid npm integrity")
        name = path[len("node_modules/"):]
        result.append((name, item, expected))
    return result


def npm_inputs(lock, cache):
    files, entries = {}, []
    for name, item, expected in selected_packages(lock):
        encoded = expected.hex()
        data = (cache / "_cacache/content-v2/sha512" / encoded[:2] / encoded[2:4] / encoded[4:]).read_bytes()
        require(len(data) <= 16 * 1024 * 1024 and hashlib.sha512(data).digest() == expected, "npm cache integrity mismatch")
        validate_package(data, name, item["version"])
        path = "upstream/npm/" + encoded + ".tgz"
        files[path] = data
        entries.append({"name": name, "version": item["version"], "licence": item["license"],
                        "build_only": bool(item.get("dev")), "archive_path": path, "resolved": item["resolved"],
                        "integrity": item["integrity"], "source_scope": "published npm tarball; original repository sources may be absent"})
    return files, entries


def validate_package(data, name, version):
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        members = archive.getmembers()
        require(len(members) <= 10000 and sum(m.size for m in members) <= 32 * 1024 * 1024, "npm contents exceed bounds")
        seen = set()
        for member in members:
            path = member.name.rstrip("/")
            safe_name(path)
            require(path == "package" or path.startswith("package/"), "npm member escapes package root")
            require((member.isfile() or member.isdir()) and path.casefold() not in seen, "npm nonregular/duplicate member")
            seen.add(path.casefold())
        package = archive.getmember("package/package.json")
        require(package.isfile() and package.size <= 128 * 1024, "Invalid npm package metadata")
        metadata = json.loads(archive.extractfile(package).read())
        require(metadata["name"] == name and metadata["version"] == version, "npm tarball identity differs from lock")


def cached_file(folder, suffix):
    candidates = sorted(folder.glob("*/*" + suffix))
    require(len(candidates) == 1, "Missing/ambiguous cached Gecko " + suffix)
    return candidates[0].read_bytes()


def gecko_inputs(files, cache, notices):
    catalog = files["gradle/libs.versions.toml"].decode("utf-8")
    version = re.search(r'^geckoview\s*=\s*"([^"]+)"', catalog, re.M).group(1)
    folder = cache / "org.mozilla.geckoview/geckoview-arm64-v8a" / version
    pom, module, aar = (cached_file(folder, suffix) for suffix in (".pom", ".module", ".aar"))
    record = gecko_record(files, pom, module, notices)
    require(record["aar_size"] == len(aar) and record["aar_sha256"] == digest(aar),
            "Gecko AAR differs from resolved module metadata")
    return {"upstream/gecko/engine.pom": pom, "upstream/gecko/engine.module": module}, record


def gecko_record(files, pom, module, notices):
    version = re.search(r'^geckoview\s*=\s*"([^"]+)"', files["gradle/libs.versions.toml"].decode("utf-8"), re.M).group(1)
    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
    root = ET.fromstring(pom)
    require(root.findtext("m:version", namespaces=ns) == version, "Gecko POM version mismatch")
    revision = root.findtext("m:scm/m:tag", namespaces=ns)
    source = root.findtext("m:scm/m:url", namespaces=ns)
    require(re.fullmatch(r"[0-9a-f]{40}", revision or "") and source ==
            "https://hg.mozilla.org/releases/mozilla-release/rev/" + revision, "Unpinned Gecko source revision")
    metadata = json.loads(module)
    require({key: metadata["component"][key] for key in ("group", "module", "version")} ==
            {"group": "org.mozilla.geckoview", "module": "geckoview-arm64-v8a", "version": version},
            "Gecko module coordinate mismatch")
    artifacts = [f for v in metadata["variants"] for f in v.get("files", []) if f["name"].endswith(".aar")]
    require(artifacts and len({(f["size"], f["sha256"]) for f in artifacts}) == 1, "Ambiguous Gecko AAR metadata")
    notice = next(c for c in notices["components"] if c["name"] == "org.mozilla.geckoview:geckoview-arm64-v8a")
    require(notice["version"] == version, "Offline Gecko notice version mismatch")
    return {
        "version": version, "aar_sha256": artifacts[0]["sha256"], "aar_size": artifacts[0]["size"], "scm_revision": revision,
        "source": source, "notice_source": notice["source"], "notice_tag_to_scm_mapping": "not independently verified",
        "verification": "local cached AAR matches resolved Gradle module metadata; POM SCM revision retained",
        "source_scope": "POM/module metadata included; full engine source and AAR are not included",
    }


def assemble(commit, files, npm_cache, gradle_cache):
    sources, ubo, notices = validate_inputs(files)
    lock = document(files, "tools/shield/package-lock.json")
    npm_files, npm = npm_inputs(lock, npm_cache)
    gecko_files, gecko = gecko_inputs(files, gradle_cache, notices)
    payload = {"project/" + name: data for name, data in files.items()}
    payload.update(npm_files)
    payload.update(gecko_files)
    index = {"schema": 1, "project_commit": commit, "scope": "local build-input preparation; not a complete source offer",
             "shield_rebuild_platform": "win32-x64", "filter_sources": sources, "ubo_mirror": ubo,
             "npm": npm, "gecko": gecko, "notice_components": notices["components"],
             "not_included": ["Full Gecko source", "Original upstream source repositories not present in npm packages",
                              "Maven dependency source/binary archives", "Node/npm/JDK/Android SDK/Gradle distribution",
                              "Live phone filter updates, profiles, signing keys and build outputs"],
             "files": [{"path": name, "size": len(data), "sha256": digest(data)} for name, data in sorted(payload.items())]}
    payload[INDEX] = json_bytes(index)
    return payload, index


def zip_bytes(payload):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, data in sorted(payload.items()):
            safe_name(name)
            entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)
    return output.getvalue()


def verify(data):
    require(len(data) <= LIMIT, "Archive exceeds size bound")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = archive.infolist()
        require(0 < len(members) <= 6000 and sum(m.file_size for m in members) <= LIMIT, "Archive contents exceed bounds")
        names = set()
        for member in members:
            safe_name(member.filename)
            require(member.filename.casefold() not in names and member.compress_type == zipfile.ZIP_STORED and
                    (member.external_attr >> 16) == 0o100644, "Duplicate/compressed/nonregular archive member")
            names.add(member.filename.casefold())
        index = json.loads(archive.read(INDEX))
        require(index["schema"] == 1, "Unknown source index schema")
        expected = [row["path"] for row in index["files"]]
        require(len(expected) == len(set(expected)) and set(expected) | {INDEX} == {m.filename for m in members}, "Unindexed/duplicate archive content")
        for item in index["files"]:
            content = archive.read(item["path"])
            require(len(content) == item["size"] and digest(content) == item["sha256"], "Archive content hash mismatch")
        project = {name[len("project/"):]: archive.read(name) for name in expected if name.startswith("project/")}
        for name in project:
            project_name(name)
        _, _, notices = validate_inputs(project)
        require(index["gecko"] == gecko_record(project, archive.read("upstream/gecko/engine.pom"),
                                               archive.read("upstream/gecko/engine.module"), notices), "Gecko source index mismatch")
        packages = selected_packages(document(project, "tools/shield/package-lock.json"))
        require(len(index["npm"]) == len(packages), "npm source index count mismatch")
        for (name, item, sri), entry in zip(packages, index["npm"]):
            require(entry["name"] == name and entry["version"] == item["version"] and
                    entry["integrity"] == item["integrity"] and entry["resolved"] == item["resolved"] and
                    hashlib.sha512(archive.read(entry["archive_path"])).digest() == sri, "npm index/integrity mismatch")
            validate_package(archive.read(entry["archive_path"]), name, item["version"])
        return index


def publish(path, data):
    require((ROOT / "logs").resolve().is_relative_to(ROOT.resolve()) and
            path.resolve().is_relative_to((ROOT / "logs").resolve()), "Output must stay in ignored project logs")
    if path.exists():
        require(path.read_bytes() == data, "Refusing to overwrite a different archive")
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        # Windows rename is atomic and refuses an existing destination. POSIX uses an exclusive link.
        if os.name == "nt":
            os.rename(temporary, path)
        else:
            os.link(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)
    return True


def verify_project(index, repo):
    commit, files = snapshot(repo, index["project_commit"])
    entries = {row["path"][len("project/"):]: row["sha256"] for row in index["files"] if row["path"].startswith("project/")}
    require(set(entries) == set(files) and all(entries[name] == digest(data) for name, data in files.items()),
            "Archive project differs from the recorded Git commit")
    return commit


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("--ref", default="HEAD")
    build.add_argument("--output", required=True, type=Path)
    build.add_argument("--npm-cache", type=Path, default=Path.home() / ("AppData/Local/npm-cache" if os.name == "nt" else ".npm"))
    build.add_argument("--gradle-cache", type=Path, default=Path.home() / ".gradle/caches/modules-2/files-2.1")
    check = sub.add_parser("verify")
    check.add_argument("archive", type=Path)
    check.add_argument("--against-git", action="store_true")
    args = parser.parse_args()
    if args.command == "verify":
        data = args.archive.read_bytes()
        index = verify(data)
        if args.against_git:
            verify_project(index, ROOT)
        print(f"PASS {index['project_commit']}: {len(index['files'])} indexed files, SHA-256 {digest(data)}")
        return
    commit, files = snapshot(ROOT, args.ref)
    payload, index = assemble(commit, files, args.npm_cache, args.gradle_cache)
    data = zip_bytes(payload)
    verify(data)
    created = publish(args.output, data)
    print(f"{'Created' if created else 'Already identical'}: {args.output}")
    print(f"Commit {commit}; {len(files)} project files; {len(index['npm'])} pinned npm packages; {len(data)} bytes")
    print(f"SHA-256 {digest(data)}")
    print("NOT INCLUDED: full upstream source/toolchains; not a complete distribution source offer. No network or phone operations.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, ET.ParseError, zipfile.BadZipFile, tarfile.TarError, subprocess.SubprocessError) as error:
        raise SystemExit(f"ABORT: {error}")
