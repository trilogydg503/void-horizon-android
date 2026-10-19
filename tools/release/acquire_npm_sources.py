"""Acquire pinned GitHub source archives and inspect correspondence, without executing them.

Outputs stay in ignored logs. This is provenance evidence, not a reproducible build
or a complete corresponding-source/distribution claim. Archives are never extracted.
"""
import argparse
import gzip
import io
import json
import posixpath
import re
import tarfile
import time
import urllib.request
from pathlib import Path, PurePosixPath

from collect_npm_metadata import NoRedirect
from source_bundle import ROOT, digest, document, json_bytes, npm_inputs, publish, require, snapshot

COMPRESSED_LIMIT = 64 * 1024 * 1024
EXPANDED_LIMIT = 256 * 1024 * 1024
FILE_LIMIT = 32 * 1024 * 1024
MEMBER_LIMIT = 100000


class BoundedReader:
    """Bound gzip output including TAR headers/PAX metadata before tarfile parses it."""
    def __init__(self, stream):
        self.stream = stream
        self.total = 0

    def read(self, size):
        data = self.stream.read(min(size, EXPANDED_LIMIT - self.total + 1))
        self.total += len(data)
        require(self.total <= EXPANDED_LIMIT, "Expanded TAR stream exceeds bound")
        return data


def source_path(name):
    # POSIX inspection only: deliberately no extraction, including on Windows.
    require(isinstance(name, str) and name and not name.startswith("/") and
            "\\" not in name and ":" not in name and
            not any(ord(c) < 32 for c in name) and
            all(p not in {"", ".", ".."} for p in name.split("/")), "Unsafe source archive path")
    return name


def plan(path, expected_hash, cache):
    require(re.fullmatch(r"[0-9a-f]{64}", expected_hash or ""), "Trusted inventory SHA-256 required")
    require(path.stat().st_size <= 8 * 1024 * 1024, "Inventory exceeds bound")
    data = path.read_bytes()
    require(digest(data) == expected_hash, "Inventory hash differs from trusted value")
    inventory = json.loads(data)
    require(inventory["schema"] == 1 and re.fullmatch(r"[0-9a-f]{40}", inventory["project_commit"]), "Invalid inventory identity")
    commit, files = snapshot(ROOT, inventory["project_commit"])
    payload, locked = npm_inputs(document(files, "tools/shield/package-lock.json"), cache)
    expected = {p["name"]: p for p in locked}
    packages = inventory["npm"]
    require(len(packages) == len(expected) and {p["name"] for p in packages} == set(expected), "Package set differs from committed lock")
    grouped, published = {}, {}
    for package in packages:
        item = expected[package["name"]]
        archive = payload[item["archive_path"]]
        require(package["version"] == item["version"] and package["licence"] == item["licence"] and
                package["build_only"] == item["build_only"] and
                package["published_integrity"] == item["integrity"] and
                package["published_tarball_sha256"] == digest(archive), "Published package identity/integrity differs")
        repo, head = package["repository"], package["declared_git_head"]
        require(isinstance(repo, str) and re.fullmatch(r"https://github.com/[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", repo) and
                all(p not in {".", ".."} for p in repo.split("/")[-2:]) and
                isinstance(head, str) and re.fullmatch(r"[0-9a-f]{40}", head), "Unsafe repository/revision")
        directory = package["repository_directory"]
        if directory is not None:
            source_path(directory)
        grouped.setdefault((repo, head), []).append(package)
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
            published[package["name"]] = {m.name.removeprefix("package/"): tar.extractfile(m).read()
                                          for m in tar if m.isfile()}
    return commit, grouped, published


def fetch(url):
    # URL is constructed exclusively from the validated pinned repository identity.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    request = urllib.request.Request(url, headers={"User-Agent": "VoidHorizon-source-preparation/1", "Accept": "application/gzip"})
    deadline = time.monotonic() + 120
    chunks, size = [], 0
    with opener.open(request, timeout=20) as response:
        require(response.status == 200, "Source archive HTTP response failed")
        require(int(response.headers.get("Content-Length", "0")) <= COMPRESSED_LIMIT, "Source archive exceeds compressed bound")
        while True:
            require(time.monotonic() <= deadline, "Source archive total request deadline exceeded")
            chunk = response.read(64 * 1024)
            if not chunk:
                break
            size += len(chunk)
            require(size <= COMPRESSED_LIMIT, "Source archive exceeds compressed bound")
            chunks.append(chunk)
    return b"".join(chunks)


def inspect_archive(data, repo, head):
    require(0 < len(data) <= COMPRESSED_LIMIT, "Invalid compressed archive size")
    root = repo.rsplit("/", 1)[1] + "-" + head
    files, links, seen, total = {}, [], set(), 0
    expanded = gzip.GzipFile(fileobj=io.BytesIO(data))
    bounded = BoundedReader(expanded)
    with expanded, tarfile.open(fileobj=bounded, mode="r|") as tar:
        for count, member in enumerate(tar, 1):
            require(count <= MEMBER_LIMIT, "Too many archive members")
            name = member.name.rstrip("/") if member.isdir() else member.name
            source_path(name)
            require(name == root or name.startswith(root + "/"), "Archive root differs from pinned commit")
            require(name not in seen, "Duplicate archive member")
            seen.add(name)
            require(0 <= member.size <= FILE_LIMIT, "Archive member exceeds bound")
            total += member.size
            require(total <= EXPANDED_LIMIT, "Expanded archive exceeds bound")
            if member.isdir():
                continue
            relative = name[len(root) + 1:]
            require(relative, "Archive root must be a directory")
            if member.issym() or member.islnk():
                target = member.linkname
                require(target and not target.startswith("/") and "\\" not in target and ":" not in target and
                        not any(ord(c) < 32 for c in target), "Unsafe archive link")
                resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), target) if member.issym() else target)
                require(resolved == root or resolved.startswith(root + "/"), "Archive link escapes source root")
                links.append({"path": relative, "target": target, "kind": "symlink" if member.issym() else "hardlink"})
                continue
            require(member.isfile() and not member.issparse(), "Unsupported special/sparse archive member")
            content = tar.extractfile(member).read(member.size + 1)
            require(len(content) == member.size, "Truncated archive member")
            files[relative] = content
        # TAR's end marker can precede gzip's footer. Verify CRC/truncation too.
        while bounded.read(64 * 1024):
            pass
    require(files, "Empty source archive")
    return files, links


def file_record(path, data):
    return {"path": path, "bytes": len(data), "sha256": digest(data)}


def package_report(package, files, published):
    manifests = []
    for path, data in files.items():
        if path == "package.json" or path.endswith("/package.json"):
            try:
                metadata = json.loads(data)
            except (ValueError, UnicodeError):
                continue
            if isinstance(metadata, dict) and metadata.get("name") == package["name"]:
                manifests.append((path, metadata))
    directory = package["repository_directory"]
    wanted = (directory + "/" if directory else "") + "package.json"
    candidates = [p for p in manifests if p[0] == wanted] if directory is not None else manifests
    match = candidates[0] if len(candidates) == 1 else None
    prefix = posixpath.dirname(match[0]) if match else None
    checks, references, unresolved = {}, {}, []

    def compare(path, data, evidence):
        key = (path, digest(data))
        checks.setdefault(key, {"source_path": path, "content_sha256": digest(data), "evidence": evidence,
                                "result": "MATCH" if files.get(path) == data else "DIFFERENT" if path in files else "MISSING"})

    for path, data in sorted(published.items()):
        if prefix is not None and path.endswith((".ts", ".tsx", ".go", ".rs", ".c", ".h")) and not path.endswith((".d.ts", ".d.tsx")):
            compare(posixpath.join(prefix, path), data, "published raw source: " + path)
        if not path.endswith(".map"):
            continue
        try:
            mapping = json.loads(data)
        except (ValueError, UnicodeError):
            unresolved.append({"map": path, "reason": "invalid JSON"})
            continue
        require(isinstance(mapping, dict), "Source map must be an object")
        sources, contents = mapping.get("sources", []), mapping.get("sourcesContent")
        require(isinstance(sources, list) and (contents is None or isinstance(contents, list)), "Malformed source map arrays")
        require(contents is None or len(sources) == len(contents), "Source map content count differs")
        if prefix is None:
            unresolved.append({"map": path, "reason": "no unique package root"})
            continue
        for number, source in enumerate(sources):
            source_root = mapping.get("sourceRoot", "")
            if not isinstance(source, str) or not isinstance(source_root, str) or any(
                    ":" in p or "\\" in p or p.startswith("/") for p in (source, source_root)):
                unresolved.append({"map": path, "reason": "external/unsupported source entry"})
                continue
            target = posixpath.normpath(posixpath.join(prefix, posixpath.dirname(path), source_root, source))
            if target == ".." or target.startswith("../"):
                unresolved.append({"map": path, "reason": "source entry outside repository"})
                continue
            references.setdefault(target, {"source_path": target, "present": target in files,
                                            "sha256": digest(files[target]) if target in files else None})
            content = contents[number] if contents is not None else None
            require(content is None or isinstance(content, str), "Malformed source map content")
            if content is not None:
                compare(target, content.encode("utf-8"), "embedded source: " + path)
            else:
                unresolved.append({"map": path, "source": source, "reason": "no embedded content; reference only"})
    records = sorted(checks.values(), key=lambda c: (c["source_path"], c["content_sha256"]))
    published_licences = []
    for path, data in sorted(published.items()):
        if re.match(r"(?i)^(licen[cs]e|copying|notice)(?:[.-]|$)", PurePosixPath(path).name):
            same = sorted(p for p, content in files.items() if content == data)
            published_licences.append({**file_record(path, data), "identical_repository_files": same})
    return {"name": package["name"], "version": package["version"], "licence": package["licence"],
            "build_only": package["build_only"], "manifest_candidates": [p for p, _ in manifests],
            "source_manifest": match[0] if match else None, "source_version": match[1].get("version") if match else None,
            "source_licence": match[1].get("license") if match else None,
            "source_build_recipe": {k: match[1][k] for k in ("scripts", "engines", "packageManager", "dependencies", "devDependencies") if k in match[1]} if match else None,
            "manifest_version_matches": bool(match and match[1].get("version") == package["version"]),
            "manifest_licence_matches": bool(match and match[1].get("license") == package["licence"]),
            "published_licences": published_licences, "source_content_checks": records,
            "content_summary": {state: sum(r["result"] == state for r in records) for state in ("MATCH", "DIFFERENT", "MISSING")},
            "source_map_references": sorted(references.values(), key=lambda r: r["source_path"]),
            "unresolved_source_maps": unresolved,
            "build_correspondence": "NOT BUILT: generated JavaScript/native binary correspondence remains unproven"}


def repository_report(data, repo, head, packages, published):
    files, links = inspect_archive(data, repo, head)
    records = [file_record(p, d) for p, d in sorted(files.items())]
    licences = [r for r in records if re.match(r"(?i)^(licen[cs]e|copying|notice)(?:[.-]|$)", PurePosixPath(r["path"]).name)]
    build_files = [r for r in records if PurePosixPath(r["path"]).name in {
        "package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "go.mod", "go.sum", "go.version", "version.txt", "Makefile", "Gruntfile.js"} or
        re.fullmatch(r"(?:tsconfig.*\.json|rollup\.config\.[cm]?js)", PurePosixPath(r["path"]).name)]
    return {"repository": repo, "declared_git_head": head, "archive_sha256": digest(data), "archive_bytes": len(data),
            "file_count": len(records), "expanded_file_bytes": sum(r["bytes"] for r in records),
            "files": records, "links_not_followed": links, "licence_files": licences, "build_inputs": build_files,
            "packages": [package_report(p, files, published[p["name"]]) for p in sorted(packages, key=lambda p: p["name"])]}


def run(inventory, expected_hash, output, cache, offline=False, source_index_sha256=None):
    logs = (ROOT / "logs").resolve()
    require(logs.is_relative_to(ROOT.resolve()) and output.resolve().is_relative_to(logs) and
            output.resolve() != logs, "Output must be under project logs")
    require(output.is_dir() if offline else not output.exists(), "Use a new output directory, or --verify-offline for existing evidence")
    if offline:
        index_path = output / "source-index.json"
        require(not index_path.is_symlink() and index_path.resolve().is_relative_to(output.resolve()), "Unsafe source index path")
        require(index_path.stat().st_size <= 32 * 1024 * 1024, "Source index exceeds bound")
        require(re.fullmatch(r"[0-9a-f]{64}", source_index_sha256 or "") and
                digest(index_path.read_bytes()) == source_index_sha256, "Trusted source index SHA-256 differs or is missing")
    commit, grouped, published = plan(inventory, expected_hash, cache)
    payload, reports = {}, []
    for (repo, head), packages in sorted(grouped.items()):
        identity = repo.removeprefix("https://github.com/")
        filename = identity.replace("/", "--") + "--" + head + ".tar.gz"
        url = "https://codeload.github.com/" + identity + "/tar.gz/" + head
        archive_path = output / filename
        require(not archive_path.is_symlink() and archive_path.resolve().is_relative_to(output.resolve()), "Unsafe source archive cache path")
        if offline:
            require(archive_path.stat().st_size <= COMPRESSED_LIMIT, "Cached source archive exceeds compressed bound")
        data = archive_path.read_bytes() if offline else fetch(url)
        result = repository_report(data, repo, head, packages, published)
        result.update({"archive_file": filename, "archive_url": url})
        reports.append(result)
        payload[filename] = data
        print("Inspected", identity, head, "files:", result["file_count"], flush=True)
    report = {"schema": 1, "project_commit": commit, "inventory_sha256": expected_hash, "repositories": reports,
              "summary": {"repositories": len(reports), "packages": sum(len(r["packages"]) for r in reports),
                          "archive_bytes": sum(r["archive_bytes"] for r in reports)},
              "limits": {"compressed_bytes_per_archive": COMPRESSED_LIMIT, "expanded_bytes_per_archive": EXPANDED_LIMIT,
                         "member_bytes": FILE_LIMIT, "members_per_archive": MEMBER_LIMIT},
              "evidence_boundary": "GitHub TLS archive at declared SHA; not signature verification, reproducible binaries or complete corresponding source. No upstream code executed."}
    result_bytes = json_bytes(report)
    if offline:
        require((output / "source-index.json").read_bytes() == result_bytes, "Offline evidence differs from completion index")
        print("Offline archive hashes and complete inspection index identical")
    else:
        output.mkdir(parents=True)
        for name, data in payload.items():
            publish(output / name, data)
        publish(output / "source-index.json", result_bytes)
    print("Index SHA-256", digest(result_bytes))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--inventory-sha256", required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    parser.add_argument("--npm-cache", type=Path, default=Path.home() / "AppData/Local/npm-cache")
    parser.add_argument("--verify-offline", action="store_true")
    parser.add_argument("--source-index-sha256", help="Trusted completion-index SHA-256; required for offline verification")
    args = parser.parse_args()
    try:
        run(args.inventory, args.inventory_sha256, args.output_directory, args.npm_cache, args.verify_offline, args.source_index_sha256)
    except (OSError, ValueError, KeyError, TypeError, tarfile.TarError) as error:
        raise SystemExit(f"ABORT: {error}")
