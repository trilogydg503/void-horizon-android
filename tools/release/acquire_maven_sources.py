"""Acquire pinned Maven source JARs and reconcile them with the cached shipped binaries.

Host-only provenance evidence under ignored logs. Nothing is extracted, compiled or
executed. Source JARs are not complete corresponding source or a reproducible build.
"""
import argparse
import hashlib
import io
import json
import posixpath
import re
import struct
import zipfile
from pathlib import Path, PurePosixPath

from source_bundle import ROOT, digest, json_bytes, publish, require, safe_name, snapshot, validate_inputs
from upstream_fetch import fetch

REPOSITORIES = {"androidx.": "https://dl.google.com/dl/android/maven2/", "": "https://repo.maven.apache.org/maven2/"}
HOSTS = {"dl.google.com", "repo.maven.apache.org"}
SOURCE_LIMIT = 32 * 1024 * 1024
TOTAL_LIMIT = 512 * 1024 * 1024
ENTRY_LIMIT = 50000
EXPANDED_LIMIT = 256 * 1024 * 1024
CLASS_LIMIT = 4 * 1024 * 1024
INDEX = "maven-sources-index.json"
LICENCE = re.compile(r"(?i)^(licen[cs]e|copying|notice)(?:[.-]|$)")


def repository_base(group):
    return next(base for prefix, base in REPOSITORIES.items() if group.startswith(prefix))


def artifact_url(group, name, version, filename):
    return repository_base(group) + "/".join((group.replace(".", "/"), name, version, filename))


def zip_members(data, limit=EXPANDED_LIMIT):
    """Validate a ZIP's names/bounds/CRCs without extraction; returns {name: info}."""
    require(0 < len(data) <= limit, "Invalid archive size")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(len(archive.infolist()) <= ENTRY_LIMIT, "Too many archive entries")
        members = [m for m in archive.infolist() if not m.is_dir()]
        require(sum(m.file_size for m in members) <= limit, "Archive expands beyond bound")
        names, folded = {}, set()
        for member in members:
            safe_name(member.filename)
            require(member.filename.casefold() not in folded, "Duplicate archive entry")
            mode = (member.external_attr >> 16) & 0o170000
            require(mode in (0, 0o100000), "Link/special archive entry")
            folded.add(member.filename.casefold())
            names[member.filename] = member
        require(archive.testzip() is None, "Archive CRC failure")
    return names


def read_member(data, name):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return archive.read(name)


def source_file(data):
    """The SourceFile attribute of a class file, or None. Bounded parser; never loads classes."""
    try:
        require(data[:4] == b"\xca\xfe\xba\xbe", "Not a class file")
        u2 = lambda p: struct.unpack_from(">H", data, p)[0]
        u4 = lambda p: struct.unpack_from(">I", data, p)[0]
        count, pos, index, pool = u2(8), 10, 1, {}
        while index < count:
            tag = data[pos]
            if tag == 1:
                length = u2(pos + 1)
                pool[index] = data[pos + 3:pos + 3 + length]
                pos += 3 + length
            elif tag in (7, 8, 16, 19, 20):
                pos += 3
            elif tag == 15:
                pos += 4
            elif tag in (3, 4, 9, 10, 11, 12, 17, 18):
                pos += 5
            elif tag in (5, 6):
                pos += 9
                index += 1
            else:
                raise ValueError("Unknown constant-pool tag")
            index += 1
        pos += 6
        pos += 2 + 2 * u2(pos)
        for _ in range(2):  # fields, then methods
            items = u2(pos)
            pos += 2
            for _ in range(items):
                attributes = u2(pos + 6)
                pos += 8
                for _ in range(attributes):
                    pos += 6 + u4(pos + 2)
        attributes = u2(pos)
        pos += 2
        for _ in range(attributes):
            name, length = pool.get(u2(pos)), u4(pos + 2)
            if name == b"SourceFile":
                require(length == 2, "Malformed SourceFile attribute")
                return pool[u2(pos + 6)].decode("utf-8", errors="replace")
            pos += 6 + length
        require(pos <= len(data), "Truncated class file")
        return None
    except (struct.error, IndexError, KeyError):
        raise ValueError("Malformed class file") from None


def binary_classes(data, kind, limit=EXPANDED_LIMIT):
    """{class path: SourceFile} for a JAR, or for an AAR's classes.jar and libs/*.jar."""
    jars = [data] if kind == "jar" else []
    if kind == "aar":
        members = zip_members(data, limit)
        jars = [read_member(data, n) for n in sorted(members) if n == "classes.jar" or re.fullmatch(r"libs/[^/]+\.jar", n)]
    classes = {}
    for jar in jars:
        members = zip_members(jar)
        with zipfile.ZipFile(io.BytesIO(jar)) as archive:
            for name, info in sorted(members.items()):
                path = re.sub(r"^META-INF/versions/\d+/", "", name)
                if not path.endswith(".class") or PurePosixPath(path).name in {"module-info.class", "package-info.class"}:
                    continue
                require(info.file_size <= CLASS_LIMIT, "Class file exceeds bound")
                classes[path] = source_file(archive.read(name))
    return classes


def correspondence(classes, sources):
    """Shipped classes' declared source files against source-JAR paths; counted per source file."""
    paths = [n for n in sources if not n.endswith("/")]
    by_name = {}
    for path in paths:
        by_name.setdefault(PurePosixPath(path).name, []).append(path)
    refs, unattributed = {}, 0
    for path, declared in classes.items():
        if declared is None:
            unattributed += 1
        else:
            refs.setdefault((posixpath.dirname(path), declared), []).append(path)
    exact, name_only, inlined, missing = 0, 0, 0, []
    for (package, declared), owners in sorted(refs.items()):
        suffix = (package + "/" if package else "") + declared
        candidates = by_name.get(PurePosixPath(declared).name, [])
        if any(c == suffix or c.endswith("/" + suffix) for c in candidates):
            exact += 1
        elif candidates:
            name_only += 1
        elif all("$$inlined$" in owner for owner in owners):
            # Kotlin copies inline-function bodies; the attribute names the inlined function's file.
            inlined += 1
        else:
            missing.append(suffix)
    return {"classes": len(classes), "classes_without_source_attribute": unattributed,
            "declared_source_files": len(refs), "matched_path": exact, "matched_name_only": name_only,
            "inlined_from_elsewhere": inlined, "missing": len(missing), "missing_paths": missing[:500],
            "method": "class-file SourceFile attribute vs. source-JAR paths; presence only, not compiled equivalence"}


def remote_binary_name(folder, cached, name, version, sha256):
    """Repository file name of a cached binary. Gradle stores KMP platform files under the
    metadata name (e.g. ui.aar); the module metadata records the URL and its SHA-256."""
    modules = sorted(folder.glob("*/*.module"))
    require(len(modules) <= 1, "Ambiguous Gradle module metadata: " + name)
    files = [f for v in json.loads(modules[0].read_bytes()).get("variants", []) for f in v.get("files", [])
             if f.get("name") == cached] if modules else []
    if not files:
        # Plain Maven artifact (no module metadata, or a legacy file the metadata does not list):
        # the repository checksum sidecar of this exact name binds it instead.
        require(re.fullmatch(re.escape(f"{name}-{version}") + r"\.(?:aar|jar)", cached), "Unexpected cached binary name: " + cached)
        return cached
    urls = {(f.get("url"), f.get("sha256")) for f in files}
    require(len(urls) == 1, "Ambiguous module file record: " + cached)
    url, declared = urls.pop()
    # Some publishers (e.g. Guava) omit file hashes; the repository SHA-1 sidecar still binds the file.
    require(declared is None or declared == sha256, "Cached binary differs from Gradle module metadata: " + cached)
    require(isinstance(url, str) and re.fullmatch(r"[A-Za-z0-9_.-]+\.(?:aar|jar)", url) and url.startswith(name + "-" + version),
            "Unreviewed module file URL: " + str(url))
    return url


def plan(inventory_path, expected_hash, cache):
    require(re.fullmatch(r"[0-9a-f]{64}", expected_hash or ""), "Trusted inventory SHA-256 required")
    require(inventory_path.stat().st_size <= 8 * 1024 * 1024, "Inventory exceeds bound")
    data = inventory_path.read_bytes()
    require(digest(data) == expected_hash, "Inventory hash differs from trusted value")
    inventory = json.loads(data)
    require(inventory["schema"] == 1 and re.fullmatch(r"[0-9a-f]{40}", inventory["project_commit"]), "Invalid inventory identity")
    commit, files = snapshot(ROOT, inventory["project_commit"])
    _, _, notices = validate_inputs(files)
    licences = {c["name"]: (c["version"], c["licence"]) for c in notices["components"] if ":" in c["name"]}
    modules = []
    for record in inventory["maven"]:
        group, name = record["coordinate"].split(":")
        version = record["version"]
        require(re.fullmatch(r"[A-Za-z0-9_.-]+", group + name + version) and ".." not in group + name + version, "Unsafe Maven coordinate")
        folder = cache / group / name / version
        poms = sorted(folder.glob("*/*.pom"))
        require(len(poms) == 1 and digest(poms[0].read_bytes()) == record["pom_sha256"], "Cached POM differs from trusted inventory: " + record["coordinate"])
        binaries = [p for p in folder.glob("*/*") if p.suffix in (".aar", ".jar") and not p.name.endswith("-sources.jar")]
        require(len(binaries) <= 1, "Ambiguous cached binary: " + record["coordinate"])
        entry = {"coordinate": record["coordinate"], "version": version, "licence": record["licence"]}
        if record["version_platform_only"]:
            entry["state"] = "VERSION PLATFORM: no shipped code"
        elif record["licence"] == "Android-SDK":
            entry["state"] = "PROPRIETARY: no open source assumed; owner retention decision"
        elif group == "org.mozilla.geckoview":
            entry["state"] = "ENGINE: see gecko_provenance.py"
        elif not binaries:
            module = sorted(folder.glob("*/*.module"))
            require(len(module) == 1, "Metadata-only module lacks Gradle metadata: " + record["coordinate"])
            variants = sorted({v.get("available-at", {}).get("module") for v in json.loads(module[0].read_bytes()).get("variants", [])} - {None})
            entry.update({"state": "METADATA ONLY: code ships in platform variants", "platform_variants": variants})
        else:
            require(licences.get(record["coordinate"]) == (version, record["licence"]), "Inventory licence differs from offline notices")
            binary = binaries[0]
            url = artifact_url(group, name, version, f"{name}-{version}-sources.jar")
            require(url == record["source_archive_candidate"], "Source URL differs from inventory candidate: " + record["coordinate"])
            content = binary.read_bytes()
            remote = remote_binary_name(folder, binary.name, name, version, digest(content))
            entry.update({"state": "BINARY", "binary": remote, "binary_kind": binary.suffix[1:],
                          "binary_sha1": hashlib.sha1(content).hexdigest(), "binary_sha256": digest(content),
                          "_binary_data": content, "_url": url,
                          "_binary_sha1_url": artifact_url(group, name, version, remote + ".sha1")})
        modules.append(entry)
    return commit, modules


def sidecar(value, length):
    if value is None:
        return None
    text = value.decode("ascii", errors="replace").strip().split()[0].lower() if value.strip() else ""
    require(re.fullmatch(r"[0-9a-f]{%d}" % length, text), "Malformed checksum sidecar")
    return text


def module_report(entry, obtain):
    url = entry["_url"]
    stem = entry["coordinate"].replace(":", "--") + "--" + entry["version"]
    classes = binary_classes(entry["_binary_data"], entry["binary_kind"])
    report = {k: v for k, v in entry.items() if not k.startswith("_")}
    if not classes:
        # e.g. Guava's listenablefuture 9999.0-empty placeholder: nothing ships, no sources exist.
        published_binary = sidecar(obtain(stem + "-binary.sha1", entry["_binary_sha1_url"], 1024, True), 40)
        require(published_binary == entry["binary_sha1"], "Cached shipped binary differs from repository checksum: " + entry["coordinate"])
        report.update({"state": "EMPTY BINARY: no classes ship", "published_binary_sha1_matches_cache": True})
        return report
    jar = obtain(stem + "-sources.jar", url, SOURCE_LIMIT, False)
    sha1 = sidecar(obtain(stem + "-sources.jar.sha1", url + ".sha1", 1024, True), 40)
    sha256 = sidecar(obtain(stem + "-sources.jar.sha256", url + ".sha256", 1024, True), 64)
    signature = obtain(stem + "-sources.jar.asc", url + ".asc", 64 * 1024, True)
    published_binary = sidecar(obtain(stem + "-binary.sha1", entry["_binary_sha1_url"], 1024, True), 40)
    require(sha1 is not None, "Repository publishes no SHA-1 for source JAR: " + entry["coordinate"])
    require(sha1 == hashlib.sha1(jar).hexdigest() and (sha256 is None or sha256 == digest(jar)), "Source JAR differs from repository checksum")
    require(published_binary is not None, "Repository publishes no SHA-1 for shipped binary: " + entry["coordinate"])
    require(published_binary == entry["binary_sha1"], "Cached shipped binary differs from repository checksum: " + entry["coordinate"])
    sources = zip_members(jar)
    licences = [{"path": n, "sha256": digest(read_member(jar, n))} for n in sorted(sources) if LICENCE.match(PurePosixPath(n).name)]
    report.update({
        "source_jar": stem + "-sources.jar", "source_url": url, "source_jar_bytes": len(jar), "source_jar_sha256": digest(jar),
        "source_entries": len(sources), "repository_sha1_matches": True, "repository_sha256": "MATCH" if sha256 else "NOT PUBLISHED",
        "published_binary_sha1_matches_cache": True,
        "signature": {"file": stem + "-sources.jar.asc", "sha256": digest(signature)} if signature else None,
        "signature_verification": "NOT VERIFIED: signer key not pinned" if signature else "NO SIGNATURE PUBLISHED",
        "licence_files": licences,
        "correspondence": correspondence(classes, sources),
    })
    return report


def run(inventory, expected_hash, output, cache, offline=False, index_sha256=None):
    logs = (ROOT / "logs").resolve()
    require(output.resolve().is_relative_to(logs) and output.resolve() != logs, "Output must be under project logs")
    require(output.is_dir() if offline else not output.exists(), "Use a new output directory, or --verify-offline for existing evidence")
    if offline:
        index = output / INDEX
        require(not index.is_symlink() and index.stat().st_size <= 32 * 1024 * 1024, "Unsafe/oversized index")
        require(re.fullmatch(r"[0-9a-f]{64}", index_sha256 or "") and digest(index.read_bytes()) == index_sha256,
                "Trusted index SHA-256 differs or is missing")
    commit, modules = plan(inventory, expected_hash, cache)
    payload, total = {}, [0]

    def obtain(name, url, limit, optional):
        require(re.fullmatch(r"[A-Za-z0-9_.-]+", name), "Unsafe evidence filename")
        path = output / name
        if offline:
            data = path.read_bytes() if path.is_file() and not path.is_symlink() else None
            require(data is not None or optional, "Missing retained evidence: " + name)
            require(data is None or len(data) <= limit, "Retained evidence exceeds bound: " + name)
        else:
            data = fetch(url, limit, HOSTS, missing_ok=optional)
        if data is not None:
            total[0] += len(data)
            require(total[0] <= TOTAL_LIMIT, "Total acquisition exceeds bound")
            payload[name] = data
        return data

    reports = []
    for entry in modules:
        if entry["state"] == "BINARY":
            reports.append(module_report(entry, obtain))
            print("Reconciled", entry["coordinate"], entry["version"], flush=True)
        else:
            reports.append(entry)
    binaries = [r for r in reports if r["state"] == "BINARY"]
    summary = {"modules": len(reports), "binary_modules_reconciled": len(binaries),
               "states": {s: sum(r["state"].startswith(s) for r in reports)
                          for s in ("BINARY", "EMPTY BINARY", "METADATA ONLY", "VERSION PLATFORM", "PROPRIETARY", "ENGINE")},
               "source_jar_bytes": sum(r["source_jar_bytes"] for r in binaries),
               "declared_source_files": sum(r["correspondence"]["declared_source_files"] for r in binaries),
               "matched_path": sum(r["correspondence"]["matched_path"] for r in binaries),
               "matched_name_only": sum(r["correspondence"]["matched_name_only"] for r in binaries),
               "inlined_from_elsewhere": sum(r["correspondence"]["inlined_from_elsewhere"] for r in binaries),
               "missing": sum(r["correspondence"]["missing"] for r in binaries),
               "modules_complete_by_path": sum(r["correspondence"]["missing"] == 0 and r["correspondence"]["matched_name_only"] == 0 for r in binaries),
               "signatures_retained": sum(bool(r["signature"]) for r in binaries)}
    report = {"schema": 1, "project_commit": commit, "inventory_sha256": expected_hash, "modules": reports, "summary": summary,
              "limits": {"source_jar_bytes": SOURCE_LIMIT, "total_bytes": TOTAL_LIMIT, "entries": ENTRY_LIMIT, "expanded_bytes": EXPANDED_LIMIT},
              "evidence_boundary": "Repository HTTPS checksums bind source JARs and cached binaries to published coordinates. "
                                   "PGP signatures retained but not verified. Presence of declared source files is not "
                                   "compiled equivalence, a reproducible build, or a complete corresponding-source offer."}
    result = json_bytes(report)
    if offline:
        require((output / INDEX).read_bytes() == result, "Offline evidence differs from completion index")
        print("Offline Maven evidence and completion index identical")
    else:
        output.mkdir(parents=True)
        for name, data in payload.items():
            publish(output / name, data)
        publish(output / INDEX, result)
    print(json.dumps(summary, sort_keys=True))
    print("Index SHA-256", digest(result))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--inventory-sha256", required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    parser.add_argument("--gradle-cache", type=Path, default=Path.home() / ".gradle/caches/modules-2/files-2.1")
    parser.add_argument("--verify-offline", action="store_true")
    parser.add_argument("--index-sha256", help="Trusted completion-index SHA-256; required for offline verification")
    args = parser.parse_args()
    try:
        run(args.inventory, args.inventory_sha256, args.output_directory, args.gradle_cache, args.verify_offline, args.index_sha256)
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as error:
        raise SystemExit(f"ABORT: {error}")
