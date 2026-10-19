"""Explicit host-only fetch of pinned npm version metadata (never code or phone traffic)."""
import argparse
import json
import urllib.request
from pathlib import Path
from urllib.parse import quote

from source_bundle import ROOT, digest, document, json_bytes, publish, require, selected_packages, snapshot


def validate_metadata(metadata, name, locked):
    require(metadata["name"] == name and metadata["version"] == locked["version"] and
            metadata["dist"]["integrity"] == locked["integrity"] and
            metadata["dist"]["tarball"] == locked["resolved"], "Registry version differs from pinned lock identity/integrity")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_):
        raise ValueError("Registry redirect refused")


def collect(ref, output):
    require((ROOT / "logs").resolve().is_relative_to(ROOT.resolve()) and
            output.resolve().is_relative_to((ROOT / "logs").resolve()) and not output.exists(),
            "Metadata collection needs a new directory under project logs")
    commit, files = snapshot(ROOT, ref)
    packages = selected_packages(document(files, "tools/shield/package-lock.json"))
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    payload, entries = {}, []
    for name, item, _ in packages:
        url = "https://registry.npmjs.org/" + quote(name, safe="@") + "/" + quote(item["version"], safe="")
        request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "VoidHorizon-source-preparation/1"})
        with opener.open(request, timeout=20) as response:
            require(response.headers.get_content_type() == "application/json", "Unexpected registry content type")
            data = response.read(2 * 1024 * 1024 + 1)
        require(len(data) <= 2 * 1024 * 1024, "Registry metadata exceeds bound")
        validate_metadata(json.loads(data), name, item)
        filename = digest((name + "@" + item["version"]).encode()) + ".json"
        payload[filename] = data
        entries.append({"name": name, "version": item["version"], "file": filename, "sha256": digest(data), "url": url})
        print("Validated metadata:", name, item["version"], flush=True)
    # Validate every response before any file is written. Index is the completion marker.
    output.mkdir(parents=True)
    for filename, data in payload.items():
        publish(output / filename, data)
    publish(output / "metadata-index.json", json_bytes({"schema": 1, "project_commit": commit, "packages": entries}))
    print("Saved", len(entries), "metadata documents; no source code downloaded or executed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    args = parser.parse_args()
    try:
        collect(args.ref, args.output_directory)
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"ABORT: {error}")
