"""Offline source-acquisition inventory from committed inputs and verified local caches.

No downloads or source-completeness/legal claim. Output is confined to ignored logs.
"""
import argparse
import io
import json
import re
import sys
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path

from source_bundle import ROOT, digest, document, gecko_inputs, json_bytes, npm_inputs, publish, require, selected_packages, snapshot, validate_inputs

sys.path.insert(0, str(ROOT / "tools/licenses"))
from list_runtime_licenses import resolved_modules
from collect_npm_metadata import validate_metadata

NS = {"m": "http://maven.apache.org/POM/4.0.0"}


def repository(value):
    """Retain only public GitHub repository identities; never execute/fetch metadata URLs."""
    if isinstance(value, dict):
        value = value.get("url", "")
    value = value or ""
    match = re.fullmatch(r"(?:git\+)?(?:https://github.com/|ssh://git@github.com/|git://github.com/|git@github.com:)([\w.-]+/[\w.-]+?)(?:\.git)?", value)
    return "https://github.com/" + match[1] if match and all(p not in {".", ".."} for p in match[1].split("/")) else None


def registry_records(folder, commit, lock):
    if folder is None:
        return {}
    index = json.loads((folder / "metadata-index.json").read_bytes())
    require(index["schema"] == 1 and index["project_commit"] == commit, "Registry metadata snapshot differs from source commit")
    expected = {name: item for name, item, _ in selected_packages(lock)}
    require(len(index["packages"]) == len(expected) and {p["name"] for p in index["packages"]} == set(expected), "Registry inventory differs from selected packages")
    result = {}
    for entry in index["packages"]:
        require(re.fullmatch(r"[0-9a-f]{64}\.json", entry["file"]), "Unsafe registry metadata filename")
        data = (folder / entry["file"]).read_bytes()
        require(digest(data) == entry["sha256"], "Registry metadata hash mismatch")
        metadata = json.loads(data)
        validate_metadata(metadata, entry["name"], expected[entry["name"]])
        result[entry["name"]] = {"metadata": metadata, "sha256": digest(data)}
    return result


def npm_sources(lock, cache, registry=None):
    payload, entries = npm_inputs(lock, cache)
    results = []
    for entry in entries:
        with tarfile.open(fileobj=io.BytesIO(payload[entry["archive_path"]]), mode="r:gz") as archive:
            metadata = json.load(archive.extractfile("package/package.json"))
        repo = repository(metadata.get("repository"))
        revision = metadata.get("gitHead")
        registered = (registry or {}).get(entry["name"])
        if registered:
            other = registered["metadata"].get("gitHead")
            require(not (revision and other) or revision == other, "Tarball and registry gitHead conflict")
            revision = revision or other
        exact = revision if isinstance(revision, str) and re.fullmatch(r"[0-9a-f]{40}", revision) else None
        directory = metadata.get("repository", {}).get("directory") if isinstance(metadata.get("repository"), dict) else None
        results.append({
            "name": entry["name"], "version": entry["version"], "licence": entry["licence"],
            "build_only": entry["build_only"], "published_integrity": entry["integrity"],
            "published_tarball_sha256": digest(payload[entry["archive_path"]]),
            "registry_metadata_sha256": registered["sha256"] if registered else None,
            "repository": repo, "repository_directory": directory, "declared_git_head": exact,
            "source_candidate": repo + "/tree/" + exact if repo and exact else None,
            "evidence": "gitHead from integrity-verified tarball or optional integrity-reconciled registry metadata; repository from tarball",
            "next_step": "Acquire exact repository tree and verify source/build correspondence" if repo and exact else
                         "Resolve original repository revision; a version tag alone is not a verified commit",
            "original_source_acquired": False,
        })
    return results


def maven_sources(report, cache, notices):
    text = report.read_text(encoding="utf-8-sig")
    require("releaseRuntimeClasspath" in text and "BUILD SUCCESSFUL" in text and
            not re.search(r"\bFAILED\b|No dependencies", text), "Incomplete/failed release dependency report")
    modules = resolved_modules(report)
    require(modules, "Empty Maven dependency inventory")
    expected = {(c["name"], c["version"]) for c in notices["components"] if ":" in c["name"]}
    actual = {(g + ":" + n, v) for g, n, v in modules if not n.endswith("-bom")}
    require(actual == expected, "Resolved release modules differ from committed notices")
    results = []
    for group, name, version in modules:
        folder = cache / group / name / version
        poms = sorted(folder.glob("*/*.pom"))
        require(len(poms) == 1, "Missing/ambiguous POM: " + group + ":" + name)
        data = poms[0].read_bytes()
        pom = ET.fromstring(data)
        pom_version = pom.findtext("m:version", namespaces=NS) or pom.findtext("m:parent/m:version", namespaces=NS)
        pom_group = pom.findtext("m:groupId", namespaces=NS) or pom.findtext("m:parent/m:groupId", namespaces=NS)
        require(pom.findtext("m:artifactId", namespaces=NS) == name and
                pom_group == group and pom_version == version, "POM identity differs from resolved coordinate: " + group + ":" + name + ":" + version)
        tag = pom.findtext("m:scm/m:tag", namespaces=NS)
        coordinate = group + ":" + name
        notice = next((c for c in notices["components"] if c["name"] == coordinate), None)
        proprietary = bool(notice and notice["licence"] == "Android-SDK")
        platform = name.endswith("-bom")
        sources = sorted(folder.glob("*/*-sources.jar"))
        prefix = "https://dl.google.com/dl/android/maven2/" if group.startswith("androidx.") else "https://repo.maven.apache.org/maven2/"
        candidate = prefix + "/".join((group.replace(".", "/"), name, version, name + "-" + version + "-sources.jar"))
        results.append({
            "coordinate": coordinate, "version": version, "version_platform_only": platform,
            "licence": notice["licence"] if notice else "platform metadata only", "pom_sha256": digest(data),
            "scm_url": pom.findtext("m:scm/m:url", namespaces=NS), "scm_tag": tag,
            "exact_scm_revision": tag if tag and re.fullmatch(r"[0-9a-f]{40}", tag) else None,
            "cached_source_jars": [{"name": p.name, "sha256": digest(p.read_bytes())} for p in sources],
            "source_archive_candidate": None if proprietary or platform or group == "org.mozilla.geckoview" else candidate,
            "candidate_verification": "not downloaded or verified; repository route requires review",
            "next_step": "Owner retention/distribution decision; no open-source archive assumed" if proprietary else
                         "Version platform; no shipped code" if platform else
                         "Acquire full engine tree at exact POM SCM revision; source JAR alone is insufficient" if group == "org.mozilla.geckoview" else
                         "Acquire and inspect original source archive, notices, and build correspondence",
            "original_source_verified": False,
        })
    return results


def inventory(repo, ref, report, npm_cache, gradle_cache, registry_folder=None):
    commit, files = snapshot(repo, ref)
    filters, ubo, notices = validate_inputs(files)
    lock = document(files, "tools/shield/package-lock.json")
    npm = npm_sources(lock, npm_cache, registry_records(registry_folder, commit, lock))
    maven = maven_sources(report, gradle_cache, notices)
    _, gecko = gecko_inputs(files, gradle_cache, notices)
    gecko["source_archive_candidate"] = "https://hg.mozilla.org/releases/mozilla-release/archive/" + gecko["scm_revision"] + ".tar.gz"
    gecko["candidate_verification"] = "not downloaded; full source and friendly-tag mapping remain unverified"
    return {"schema": 1, "project_commit": commit, "scope": "source acquisition plan; not a complete source offer",
            "dependency_report_sha256": digest(report.read_bytes()), "npm": npm, "maven": maven,
            "gecko": gecko, "filter_sources": filters, "ubo_mirror": ubo,
            "summary": {"npm_packages": len(npm), "npm_with_declared_exact_commit": sum(bool(p["declared_git_head"]) for p in npm),
                        "maven_modules": len(maven), "maven_notice_components": sum(not p["version_platform_only"] for p in maven),
                        "proprietary_components": sum(p["licence"] == "Android-SDK" for p in maven),
                        "cached_source_jars": sum(len(p["cached_source_jars"]) for p in maven)},
            "gates": ["Full upstream trees/source archives not acquired or verified",
                      "GPL source offer/distribution wording and Play-services retention need owner decisions",
                      "Signing/release packaging and release runtime acceptance are separate"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("report", type=Path)
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--registry-metadata", type=Path)
    parser.add_argument("--npm-cache", type=Path, default=Path.home() / "AppData/Local/npm-cache")
    parser.add_argument("--gradle-cache", type=Path, default=Path.home() / ".gradle/caches/modules-2/files-2.1")
    args = parser.parse_args()
    result = inventory(ROOT, args.ref, args.report, args.npm_cache, args.gradle_cache, args.registry_metadata)
    data = json_bytes(result)
    created = publish(args.output, data)
    print("Created" if created else "Already identical", args.output)
    print(json.dumps(result["summary"], sort_keys=True))
    print("SHA-256", digest(data))
    print("Original source verification/distribution: NOT COMPLETE. No network/phone/signing operations.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, ET.ParseError, tarfile.TarError) as error:
        raise SystemExit(f"ABORT: {error}")
