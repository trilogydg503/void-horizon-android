"""Negative integrity/privacy tests use synthetic caches and disposable local Git repositories."""
import base64
import hashlib
import io
import json
import subprocess
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

from source_bundle import (INDEX, ROOT, assemble, digest, json_bytes, project_name, publish,
                           safe_name, snapshot, validate_inputs, validate_package, verify, verify_project, zip_bytes)
from rebuild_source_bundle import rebuild


def package_bytes(name="fixture", version="1.0.0"):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:gz") as archive:
        data = json_bytes({"name": name, "version": version})
        info = tarfile.TarInfo("package/package.json")
        info.size = len(data)
        archive.addfile(info, io.BytesIO(data))
    return stream.getvalue()


class SourceBundleTest(unittest.TestCase):
    def setUp(self):
        (ROOT / "logs").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="bundle-test-", dir=ROOT / "logs")
        self.work = Path(self.temp.name)
        self.assertTrue(self.work.resolve().is_relative_to((ROOT / "logs").resolve()))
        self.addCleanup(self.temp.cleanup)
        self.npm = self.work / "npm"
        self.gradle = self.work / "gradle"
        package = package_bytes()
        sri = hashlib.sha512(package).digest()
        encoded = sri.hex()
        cached = self.npm / "_cacache/content-v2/sha512" / encoded[:2] / encoded[2:4] / encoded[4:]
        cached.parent.mkdir(parents=True)
        cached.write_bytes(package)
        self.cached = cached
        version = "158.0.20261007201254"
        folder = self.gradle / "org.mozilla.geckoview/geckoview-arm64-v8a" / version / "hash"
        folder.mkdir(parents=True)
        self.aar = folder / "engine.aar"
        self.aar.write_bytes(b"synthetic engine")
        (folder / "engine.module").write_bytes(json_bytes({"component": {"group": "org.mozilla.geckoview", "module": "geckoview-arm64-v8a", "version": version}, "variants": [{"files": [
            {"name": "engine.aar", "size": len(self.aar.read_bytes()), "sha256": digest(self.aar.read_bytes())}]}]}))
        revision = "a" * 40
        (folder / "engine.pom").write_text('<project xmlns="http://maven.apache.org/POM/4.0.0">' +
            f'<version>{version}</version><scm><tag>{revision}</tag><url>https://hg.mozilla.org/releases/mozilla-release/rev/{revision}</url></scm></project>', encoding="utf-8")
        self.files = {
            "README.md": b"committed fixture", "gradle/libs.versions.toml": f'geckoview = "{version}"\n'.encode(),
            "tools/shield/lists/easylist.txt": b"filter", "tools/shield/lists/ubo/resources.json": b"{}",
            "tools/shield/lists/SOURCES.json": json_bytes({"lists": [{"file": "easylist.txt", "title": "EasyList", "version": "1",
                "url": "https://easylist.to/easylist/easylist.txt", "sha256": digest(b"filter")}]}),
            "tools/shield/lists/ubo/SOURCES.json": json_bytes({"commit": revision, "source": "https://github.com/fixture/tree/" + revision,
                "filters": {"commit": "b" * 40, "source": "https://github.com/uassets/tree/" + "b" * 40},
                "files": [{"file": "resources.json", "sha256": digest(b"{}")}]}),
            "tools/shield/package-lock.json": json_bytes({"lockfileVersion": 3, "packages": {"": {}, "node_modules/fixture": {
                "version": "1.0.0", "license": "MIT", "resolved": "https://registry.npmjs.org/fixture/-/fixture-1.0.0.tgz",
                "integrity": "sha512-" + base64.b64encode(sri).decode()}}}),
            "app/src/main/assets/notices/licenses/MIT.txt": b"fixture licence",
            "app/src/main/assets/notices/notices.json": json_bytes({"licences": {"MIT": {"text": "licenses/MIT.txt"}}, "components": [
                {"name": "fixture", "version": "1.0.0", "licence": "MIT", "source": "https://www.npmjs.com/package/fixture/v/1.0.0"},
                {"name": "EasyList", "version": "1", "source": "https://easylist.to/easylist/easylist.txt"},
                {"name": "uBO", "version": revision[:12], "licence": "GPL-3.0", "source": "https://github.com/fixture/tree/" + revision},
                {"name": "uAssets", "version": "b" * 12, "licence": "GPL-3.0", "source": "https://github.com/uassets/tree/" + "b" * 40},
                {"name": "org.mozilla.geckoview:geckoview-arm64-v8a", "version": version,
                 "source": "https://github.com/mozilla-firefox/firefox/tree/FIREFOX_158_0_BUILD2/mobile/android/geckoview"}]}),
        }
        for variant in ("main", "debug"):
            self.files[f"app/src/{variant}/assets/shield/engine.bin"] = b"fixture engine"
            self.files[f"app/src/{variant}/assets/shield/engine-info.json"] = json_bytes({"engineSha256": digest(b"fixture engine")})

    def payload(self):
        return assemble("b" * 40, self.files, self.npm, self.gradle)[0]

    def test_repeat_is_byte_identical_and_verifies(self):
        payload = self.payload()
        first = zip_bytes(payload)
        self.assertEqual(first, zip_bytes(payload))
        self.assertEqual(verify(first)["project_commit"], "b" * 40)

    def test_corrupt_npm_cache_aborts_before_output(self):
        self.cached.write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "integrity"):
            self.payload()
        self.assertFalse((self.work / "output.zip").exists())

    def test_wrong_tarball_identity_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "identity"):
            validate_package(package_bytes("other"), "fixture", "1.0.0")

    def test_corrupt_gecko_binary_is_rejected(self):
        self.aar.write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "Gecko AAR"):
            self.payload()

    def test_filter_hash_mismatch_is_rejected(self):
        self.files["tools/shield/lists/easylist.txt"] = b"changed"
        with self.assertRaisesRegex(ValueError, "provenance"):
            self.payload()

    def test_stale_notice_version_is_rejected(self):
        notices = json.loads(self.files["app/src/main/assets/notices/notices.json"])
        notices["components"][0]["version"] = "wrong"
        self.files["app/src/main/assets/notices/notices.json"] = json_bytes(notices)
        with self.assertRaisesRegex(ValueError, "notice"):
            validate_inputs(self.files)

    def test_corrupt_archive_file_is_rejected(self):
        payload = self.payload()
        payload["project/README.md"] = b"changed"
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            verify(zip_bytes(payload))

    def test_unindexed_archive_file_is_rejected(self):
        payload = self.payload()
        payload["extra.txt"] = b"unindexed"
        with self.assertRaisesRegex(ValueError, "Unindexed"):
            verify(zip_bytes(payload))

    def test_parent_drive_backslash_and_windows_device_paths_are_rejected(self):
        for name in ("../escape", "/absolute", "C:/drive", "project\\escape", "project/CON.txt", "project/trailing. "):
            with self.subTest(name=name), self.assertRaises(ValueError):
                safe_name(name)

    def test_tracked_private_and_generated_paths_are_rejected(self):
        for name in ("local.properties", "tools/owner.key", "app/build/data.txt", "logs/profile.json", "profile/session.json"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                project_name(name)

    def test_every_tracked_project_path_is_reviewed(self):
        """BUG-120: a new root document must be reviewed in here, not discovered by a release preflight."""
        listed = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True).stdout
        names = [n for n in listed.decode("utf-8").split("\0") if n]
        self.assertIn("README.md", names)
        for name in names:
            with self.subTest(name=name):
                project_name(name)

    def test_archive_case_collision_is_rejected(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            for name in ("same", "SAME"):
                member = zipfile.ZipInfo(name)
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                archive.writestr(member, b"same")
        with self.assertRaises(ValueError):
            verify(stream.getvalue())

    def test_existing_artifact_is_never_overwritten(self):
        output = self.work / "output.zip"
        self.assertTrue(publish(output, b"first"))
        self.assertFalse(publish(output, b"first"))
        with self.assertRaisesRegex(ValueError, "overwrite"):
            publish(output, b"second")
        self.assertEqual(output.read_bytes(), b"first")

    def test_output_outside_logs_is_rejected_without_writing(self):
        with self.assertRaises(ValueError):
            publish(ROOT / "forbidden-artifact.zip", b"never")
        self.assertFalse((ROOT / "forbidden-artifact.zip").exists())

    def test_forged_gecko_index_is_rejected(self):
        payload = self.payload()
        index = json.loads(payload[INDEX])
        index["gecko"]["scm_revision"] = "0" * 40
        payload[INDEX] = json_bytes(index)
        with self.assertRaisesRegex(ValueError, "Gecko source index"):
            verify(zip_bytes(payload))

    def test_rebuild_hash_mismatch_writes_nothing(self):
        archive = self.work / "archive.zip"
        archive.write_bytes(zip_bytes(self.payload()))
        target = self.work / "rebuild"
        with self.assertRaisesRegex(ValueError, "trusted SHA-256"):
            rebuild(archive, "0" * 64, target, Path("unused-node"), Path("unused-npm"))
        self.assertFalse(target.exists())

    def test_rebuild_preserves_existing_owner_directory(self):
        archive = self.work / "archive.zip"
        archive.write_bytes(zip_bytes(self.payload()))
        target = self.work / "owner"
        target.mkdir()
        (target / "keep.txt").write_bytes(b"owner data")
        with self.assertRaisesRegex(ValueError, "new directory"):
            rebuild(archive, digest(archive.read_bytes()), target, Path("unused-node"), Path("unused-npm"))
        self.assertEqual((target / "keep.txt").read_bytes(), b"owner data")

    def test_git_snapshot_excludes_untracked_and_modified_owner_bytes(self):
        repo = self.work / "repo"
        repo.mkdir()
        def git(*args):
            return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
        git("init")
        (repo / "README.md").write_bytes(b"committed")
        git("add", "README.md")
        git("-c", "user.name=jass3n1337", "-c", "user.email=53981802+trilogydg503@users.noreply.github.com", "commit", "-m", "fixture")
        (repo / "README.md").write_bytes(b"owner change")
        (repo / "local.properties").write_bytes(b"private owner bytes")
        commit, files = snapshot(repo, "HEAD")
        self.assertEqual(files, {"README.md": b"committed"})
        index = {"project_commit": commit, "files": [{"path": "project/README.md", "sha256": digest(b"committed")} ]}
        self.assertEqual(verify_project(index, repo), commit)
        index["files"][0]["sha256"] = digest(b"different")
        with self.assertRaisesRegex(ValueError, "recorded Git commit"):
            verify_project(index, repo)
        self.assertEqual((repo / "README.md").read_bytes(), b"owner change")
        self.assertEqual((repo / "local.properties").read_bytes(), b"private owner bytes")


if __name__ == "__main__":
    unittest.main()
