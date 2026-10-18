"""Verify/extract a known local bundle and rebuild Shield offline in a new ignored folder.

Requires Windows x64 Node/npm already installed. No package lifecycle scripts,
Gradle, phone operations, source-tree writes or recursive cleanup are performed.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

from source_bundle import ROOT, digest, json_bytes, require, verify


def run(command, cwd, env, log):
    result = subprocess.run([str(part) for part in command], cwd=cwd, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=180, check=False)
    log.write_bytes(result.stdout)
    require(result.returncode == 0, f"Offline command failed; inspect {log.name}")
    return result.stdout.decode("utf-8", errors="replace")


def rebuild(archive, expected_hash, work, node, npm_cli):
    data = archive.read_bytes()
    require(digest(data) == expected_hash, "Archive differs from the supplied trusted SHA-256")
    index = verify(data)
    require(work.resolve().is_relative_to((ROOT / "logs").resolve()) and not work.exists(),
            "Rebuild needs a new directory beneath project logs")
    environment = os.environ.copy()
    environment.update({"NPM_CONFIG_OFFLINE": "true", "NPM_CONFIG_AUDIT": "false", "NPM_CONFIG_FUND": "false",
                        "NPM_CONFIG_UPDATE_NOTIFIER": "false"})
    platform = subprocess.check_output([str(node), "-p", "process.platform+'-'+process.arch"], env=environment).decode().strip()
    require(platform == index["shield_rebuild_platform"], "Bundle rebuild platform differs from Node")
    work.mkdir(parents=True)
    report = {"status": "FAIL", "project_commit": index["project_commit"], "archive_sha256": expected_hash}
    try:
        with zipfile.ZipFile(archive) as bundle:
            for member in bundle.infolist():
                target = work / member.filename
                require(target.resolve().is_relative_to(work.resolve()), "Extraction escapes new work directory")
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as output:
                    output.write(bundle.read(member))
        userconfig = work / "empty.npmrc"
        globalconfig = work / "empty-global.npmrc"
        userconfig.write_bytes(b"")
        globalconfig.write_bytes(b"")
        logs = work / "verification"
        logs.mkdir()
        project = work / "project"
        shield = project / "tools/shield"
        common = ["--offline", "--ignore-scripts", "--no-audit", "--no-fund", "--update-notifier=false",
                  "--cache", work / "npm-cache", "--userconfig", userconfig, "--globalconfig", globalconfig]
        npm = [node, npm_cli]
        for i, package in enumerate(index["npm"]):
            run(npm + ["cache", "add", work / package["archive_path"], *common], shield, environment, logs / f"cache-{i:02d}.txt")
        run(npm + ["ci", *common], shield, environment, logs / "npm-ci.txt")
        run([node, "build.mjs"], shield, environment, logs / "shield-build.txt")
        prefixes = ("project/app/src/main/assets/shield/", "project/app/src/debug/assets/shield/")
        subset = "project/tools/shield/lists/ubo/youtube-subset.txt"
        outputs = {row["path"]: row["sha256"] for row in index["files"] if row["path"].startswith(prefixes) or row["path"] == subset}
        actual = {p.relative_to(work).as_posix() for prefix in prefixes for p in (work / prefix).rglob("*") if p.is_file()} | {subset}
        require(actual == set(outputs), "Shield build output file set changed")
        differences = [name for name, expected in outputs.items() if digest((work / name).read_bytes()) != expected]
        require(not differences, "Rebuilt Shield differs: " + ", ".join(differences))
        engine = run([node, "test.mjs"], shield, environment, logs / "engine-tests.txt")
        node_tests = run([node, "--test", "--test-reporter=tap", "policy.test.mjs", "youtube-media-controls.test.mjs",
                          "update.test.mjs", "private-transport.test.mjs"], shield, environment, logs / "node-tests.txt")
        tests = int(re.search(r"^# tests (\d+)$", node_tests, re.M).group(1))
        require(tests > 0 and re.search(r"^# fail 0$", node_tests, re.M) and
                re.search(r"^# skipped 0$", node_tests, re.M), "Node test totals missing/failing/skipped")
        engine_checks = len(re.findall(r"^ok\s", engine, re.M))
        require(engine_checks > 0, "No engine checks executed")
        report.update({"status": "PASS", "shield_files_byte_identical": len(outputs), "engine_checks": engine_checks,
                       "node_tests": tests, "node": subprocess.check_output([str(node), "--version"]).decode().strip(),
                       "npm": run(npm + ["--version"], shield, environment, logs / "npm-version.txt").strip(),
                       "scope": "Shield build inputs only; no APK, full upstream-source or device acceptance claim"})
    except Exception as error:
        report["error"] = str(error)
        raise
    finally:
        (work / "rebuild-result.json").write_bytes(json_bytes(report))
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("archive", type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--work", required=True, type=Path)
    node = Path(shutil.which("node") or "node.exe")
    parser.add_argument("--node", type=Path, default=node)
    parser.add_argument("--npm-cli", type=Path, default=node.parent / "node_modules/npm/bin/npm-cli.js")
    args = parser.parse_args()
    rebuild(args.archive.resolve(), args.sha256, args.work.resolve(), args.node.resolve(), args.npm_cli.resolve())


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, AttributeError, subprocess.SubprocessError, zipfile.BadZipFile) as error:
        raise SystemExit(f"ABORT: {error}")
