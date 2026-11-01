"""Read-only checks of an already-approved release APK before device acceptance.

Never builds, signs, installs, launches, or changes a phone/profile. Requires trusted
APK and certificate SHA-256 values; a passing result is not release acceptance.
"""
import argparse
import contextlib
import io
import json
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from audit_release import A, PACKAGE, check_backup, check_manifest, check_copied_images
from source_bundle import ROOT, cached_file, digest, document, gecko_inputs, json_bytes, publish, require, safe_name, snapshot, validate_inputs

# BUG-060: with minified release builds AGP compiles the libraries' baseline profiles
# (Compose ships one) into this exact pair. Generated, so bounded and magic-checked only.
ART_PROFILES = {"assets/dexopt/baseline.prof": b"pro\0", "assets/dexopt/baseline.profm": b"prm\0"}
ART_PROFILE_LIMIT = 4 * 1024 * 1024


def command(args):
    result = subprocess.run([str(a) for a in args], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            timeout=120, check=False)
    require(result.returncode == 0, "SDK inspection command failed (no candidate PASS)")
    return result.stdout.decode("utf-8", errors="strict")


def decode_tree(text):
    """Decode the bounded aapt2 XML tree format; refuse ambiguous attributes/root layout."""
    stack = []
    root = None
    for line in text.splitlines():
        match = re.fullmatch(r"(\s*)E: ([\w.-]+)(?: \(line=\d+\))?", line)
        if match:
            indent = len(match[1])
            while stack and stack[-1][0] >= indent:
                stack.pop()
            node = ET.Element(match[2])
            if stack:
                stack[-1][1].append(node)
            else:
                require(root is None, "Multiple aapt2 XML roots")
                root = node
            stack.append((indent, node))
        elif line.lstrip().startswith("A:"):
            require(stack, "aapt2 attribute before root")
            raw = line.strip()[3:]
            key, value = raw.split("=", 1)
            key = re.sub(r"\(0x[0-9a-fA-F]+\)$", "", key)
            key = A + key.rsplit(":", 1)[-1] if key.startswith("http://schemas.android.com/apk/res/android:") else key
            require(key not in stack[-1][1].attrib, "Duplicate aapt2 attribute")
            value = value.split(" (Raw:", 1)[0]
            if value.startswith('"'):
                value = json.loads(value)
            stack[-1][1].set(key, value)
    require(root is not None, "Missing aapt2 XML root")
    return root


def certificate(text, expected):
    text = "\n".join(text.splitlines())
    signers = re.findall(r"^Signer #\d+ certificate SHA-256 digest: ([0-9a-fA-F]{64})$", text, re.M)
    require(len(signers) == 1 and signers[0].lower() == expected.lower(), "Signer differs from trusted release certificate")
    require(not re.search(r"^Signer #\d+ certificate DN: .*CN=Android Debug(?:,|$)", text, re.M), "Android Debug signing certificate is not a release candidate")
    require(re.search(r"^Verifies$", text, re.M), "APK signature verification did not succeed")
    return signers[0].lower()


def resource_path(text, resource_id, name):
    lines = text.splitlines()
    pattern = rf"\s*resource {re.escape(resource_id)} xml/{re.escape(name)}"
    starts = [i for i, line in enumerate(lines) if re.fullmatch(pattern, line)]
    require(len(starts) == 1, "Missing/ambiguous backup resource identity")
    paths = []
    for line in lines[starts[0] + 1:]:
        if re.match(r"\s*resource ", line):
            break
        if line.strip():
            match = re.fullmatch(r"\s*\(\) \(file\) (res/[^ ]+\.xml) type=XML", line)
            require(match is not None, "Qualified/ambiguous backup resource requires review")
            safe_name(match[1])
            paths.append(match[1])
    require(len(paths) == 1, "Missing/overlaid backup resource")
    return paths[0]


def manifest_policy(manifest, resources, read_xml):
    app = manifest.find("application")
    require(app is not None, "Missing application")
    for attribute, name in (("fullBackupContent", "backup_rules"), ("dataExtractionRules", "data_extraction_rules")):
        reference = app.get(A + attribute, "")
        require(re.fullmatch(r"@0x[0-9a-fA-F]+", reference), "Missing binary backup resource reference")
        path = resource_path(resources, reference[1:], name)
        rules = read_xml(path)
        if name == "backup_rules":
            require(rules.tag == "full-backup-content", "Wrong legacy backup schema")
            check_backup(rules)
        else:
            require(rules.tag == "data-extraction-rules", "Wrong modern backup schema")
            for mode in ("cloud-backup", "device-transfer"):
                section = rules.find(mode)
                require(section is not None, "Missing transfer/backup mode")
                check_backup(section)
        app.set(A + attribute, "@xml/" + name)
    images = next((p for p in app.findall("provider")
                   if p.get(A + "name") == "androidx.core.content.FileProvider"), None)
    require(images is not None, "Missing Copy image provider")
    metadata = images.find("meta-data")
    require(metadata is not None, "Missing Copy image path metadata")
    reference = metadata.get(A + "resource", "")
    require(re.fullmatch(r"@0x[0-9a-fA-F]+", reference), "Missing binary Copy image path reference")
    path = resource_path(resources, reference[1:], "copied_images")
    check_copied_images(read_xml(path))
    metadata.set(A + "resource", "@xml/copied_images")
    with contextlib.redirect_stdout(io.StringIO()):
        check_manifest(manifest)
    sdk = manifest.find("uses-sdk")
    require(sdk is not None and sdk.get(A + "minSdkVersion") == "26" and sdk.get(A + "targetSdkVersion") == "37",
            "Review changed min/target SDK")


def apk_assets(data, files, omni):
    prefix = "app/src/main/assets/"
    expected = {"assets/" + name[len(prefix):]: value for name, value in files.items() if name.startswith(prefix)}
    expected["assets/omni.ja"] = omni
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        names = [p.filename for p in entries]
        require(len(names) == len(set(names)), "Duplicate APK members")
        # AAPT/R8 legitimately emits res/zR.png and res/zr.png. Android ZIP lookup
        # is case-sensitive and this inspector never extracts members on Windows.
        reviewed_names = [n for n in names if not n.startswith("res/")]
        require(len(reviewed_names) == len({n.casefold() for n in reviewed_names}),
                "Case-colliding non-resource APK members")
        for name in names:
            safe_name(name.rstrip("/"))
        packaged = {n for n in names if n.startswith("assets/") and not n.endswith("/")}
        profiles = packaged & set(ART_PROFILES)
        require(profiles in (set(), set(ART_PROFILES)), "Incomplete AGP ART profile pair")
        for name in profiles:
            require(0 < archive.getinfo(name).file_size <= ART_PROFILE_LIMIT and
                    archive.read(name)[:4] == ART_PROFILES[name], "Unexpected ART profile asset: " + name)
        require(packaged - profiles == set(expected),
                "APK asset set differs from reviewed main assets, pinned Gecko omni.ja and AGP ART profiles")
        for name, value in expected.items():
            require(archive.getinfo(name).file_size == len(value) and digest(archive.read(name)) == digest(value),
                    "Packaged asset differs from committed release input: " + name)
        native = {name.split("/")[1] for name in names if name.startswith("lib/") and name.endswith(".so")}
        require(native == {"arm64-v8a"}, "Review changed native ABI set")
        require("classes.dex" in names, "Missing app dex")
    return len(expected) + len(profiles)


def r8_records(folder):
    result = {}
    for name in ("mapping.txt", "configuration.txt", "usage.txt"):
        path = folder / name
        require(path.is_file() and 0 < path.stat().st_size <= 64 * 1024 * 1024, "Missing/oversized R8 evidence: " + name)
        data = path.read_bytes()
        if name == "mapping.txt":
            text = "\n".join(data.decode("utf-8-sig").splitlines())
            require("# compiler: R8" in text and "# compiler_version:" in text and
                    re.search(r"^com\.voidhorizon\.[^\n]+ -> [^\n]+:$", text, re.M), "Missing R8/app mapping evidence")
        result[name] = {"size": len(data), "sha256": digest(data)}
    return result


def version_policy(manifest, build):
    code = re.search(r"\bversionCode\s*=\s*(\d+)", build)
    name = re.search(r'\bversionName\s*=\s*"([^\"]+)"', build)
    require(code is not None and name is not None, "Review changed version declaration format")
    require(manifest.get(A + "versionCode") == code[1] and manifest.get(A + "versionName") == name[1],
            "Packaged version differs from committed release version")


def inspect(apk, apk_hash, signer_hash, ref, sdk_tools, java, mapping, gradle_cache, run=command):
    require(re.fullmatch(r"[0-9a-fA-F]{64}", apk_hash) and re.fullmatch(r"[0-9a-fA-F]{64}", signer_hash), "Trusted SHA-256 values required")
    require(0 < apk.stat().st_size <= 512 * 1024 * 1024, "APK size exceeds bound")
    data = apk.read_bytes()
    require(digest(data) == apk_hash.lower(), "APK differs from trusted SHA-256")
    commit, files = snapshot(ROOT, ref)
    _, _, notices = validate_inputs(files)
    signed = run([java, "-jar", sdk_tools / "lib/apksigner.jar", "verify", "--verbose", "--print-certs", apk])
    signer = certificate(signed, signer_hash)
    aapt = sdk_tools / "aapt2.exe"
    read_xml = lambda path: decode_tree(run([aapt, "dump", "xmltree", apk, "--file", path]))
    manifest = read_xml("AndroidManifest.xml")
    require(manifest.get("package") == PACKAGE, "Wrong release package (debug/test APK refused)")
    version_policy(manifest, files["app/build.gradle.kts"].decode("utf-8"))
    resources = run([aapt, "dump", "resources", apk])
    manifest_policy(manifest, resources, read_xml)
    _, gecko = gecko_inputs(files, gradle_cache, notices)
    aar = cached_file(gradle_cache / "org.mozilla.geckoview/geckoview-arm64-v8a" / gecko["version"], ".aar")
    with zipfile.ZipFile(io.BytesIO(aar)) as engine:
        omni = engine.read("assets/omni.ja")
    count = apk_assets(data, files, omni)
    r8 = r8_records(mapping)
    return {"schema": 1, "status": "PREFLIGHT_PASS_DEVICE_NOT_RUN", "project_commit": commit,
            "apk_sha256": apk_hash.lower(), "apk_bytes": len(data), "certificate_sha256": signer,
            "package": PACKAGE, "checked_assets": count, "r8_records": r8,
            "version_code": manifest.get(A + "versionCode"), "version_name": manifest.get(A + "versionName"),
            "limits": ["Source commit binds reviewed assets, not a reproducible APK/code-build proof",
                       "R8 files must be retained from this exact trusted build; hashes alone do not prove build linkage",
                       "AGP ART baseline profiles are generated: only name, pair, size bound and magic are checked",
                       "No install/runtime/network/media/accessibility or OEM backup/transfer acceptance",
                       "No signing/distribution approval implied"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("apk", type=Path)
    parser.add_argument("--apk-sha256", required=True)
    parser.add_argument("--certificate-sha256", required=True)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--sdk-tools", required=True, type=Path)
    parser.add_argument("--java", required=True, type=Path)
    parser.add_argument("--r8", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--gradle-cache", type=Path, default=Path.home() / ".gradle/caches/modules-2/files-2.1")
    args = parser.parse_args()
    report = inspect(args.apk, args.apk_sha256, args.certificate_sha256, args.ref, args.sdk_tools, args.java, args.r8, args.gradle_cache)
    publish(args.output, json_bytes(report))
    print(report["status"], args.output)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, ET.ParseError, zipfile.BadZipFile, subprocess.SubprocessError) as error:
        raise SystemExit(f"FAIL candidate preflight: {error}")
