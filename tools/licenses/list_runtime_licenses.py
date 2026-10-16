"""List the licence each shipped Maven module declares, from the local Gradle cache.

Usage (from the project root, after a build has resolved dependencies):

    .\\gradlew.bat :app:dependencies --configuration releaseRuntimeClasspath --console=plain | Set-Content -Encoding utf8 logs\\release-deps.txt
    python tools\\licenses\\list_runtime_licenses.py logs\\release-deps.txt

Reads only local files (no network). A module whose POM (and parent POMs) declares no
licence is printed as UNDECLARED so it can be checked by hand. Exit 1 if any is UNDECLARED.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CACHE = Path.home() / ".gradle" / "caches" / "modules-2" / "files-2.1"
COORD = re.compile(r"--- ([\w.\-]+):([\w.\-]+):([\w.\-]+)(?: -> ([\w.\-]+))?")


def resolved_modules(report):
    modules = set()
    for line in report.read_text(encoding="utf-8-sig").splitlines():
        match = COORD.search(line)
        if match:
            group, name, declared, resolved = match.groups()
            modules.add((group, name, resolved or declared))
    return sorted(modules)


def find_pom(group, name, version):
    folder = CACHE / group / name / version
    return next(iter(sorted(folder.glob("*/*.pom"))), None) if folder.is_dir() else None


def strip(tag):
    return tag.rsplit("}", 1)[-1]


def child(node, name):
    return next((c for c in node if strip(c.tag) == name), None)


def licences(group, name, version, depth=0):
    pom = find_pom(group, name, version)
    if pom is None:
        return None, "POM not in cache"
    root = ET.parse(pom).getroot()
    block = child(root, "licenses")
    found = []
    if block is not None:
        for lic in block:
            label = child(lic, "name")
            url = child(lic, "url")
            found.append((label.text or "").strip() if label is not None else (url.text or "").strip())
    if found or depth >= 5:
        return found, None
    parent = child(root, "parent")
    if parent is None:
        return found, None
    values = [child(parent, k) for k in ("groupId", "artifactId", "version")]
    if any(v is None for v in values):
        return found, None
    return licences(*(v.text.strip() for v in values), depth=depth + 1)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: list_runtime_licenses.py <dependency report>")
    undeclared = 0
    for group, name, version in resolved_modules(Path(sys.argv[1])):
        found, problem = licences(group, name, version)
        if problem or not found:
            undeclared += 1
            text = f"UNDECLARED ({problem or 'no <licenses> in POM or parents'})"
        else:
            text = "; ".join(found)
        print(f"{group}:{name}:{version}\t{text}")
    print(f"modules checked; undeclared: {undeclared}", file=sys.stderr)
    return 1 if undeclared else 0


if __name__ == "__main__":
    sys.exit(main())
