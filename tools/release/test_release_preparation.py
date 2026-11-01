"""Host-only provenance/candidate policy regressions; no release build, keys or phone."""
import base64
import copy
import hashlib
import io
import json
import tarfile
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from candidate_preflight import A, apk_assets, certificate, decode_tree, inspect, manifest_policy, r8_records, resource_path, version_policy
from dependency_sources import ROOT, maven_sources, npm_sources, registry_records, repository
from collect_npm_metadata import NoRedirect, collect, validate_metadata


class PreparationTest(unittest.TestCase):
    def setUp(self):
        logs = (ROOT / "logs").resolve()
        self.assertTrue(logs.is_relative_to(ROOT.resolve()))
        self.temp = tempfile.TemporaryDirectory(prefix="release-prep-", dir=logs)
        self.work = Path(self.temp.name)
        self.assertTrue(self.work.resolve().is_relative_to(logs))
        self.addCleanup(self.temp.cleanup)

    def npm(self, head="a" * 40):
        output = io.BytesIO()
        with tarfile.open(fileobj=output, mode="w:gz") as archive:
            data = json.dumps({"name": "fixture", "version": "1", "gitHead": head,
                               "repository": {"url": "git+ssh://git@github.com/owner/repo.git", "directory": "packages/fixture"}}).encode()
            member = tarfile.TarInfo("package/package.json")
            member.size = len(data)
            archive.addfile(member, io.BytesIO(data))
        data = output.getvalue()
        hashed = hashlib.sha512(data).digest()
        code = hashed.hex()
        cached = self.work / "_cacache/content-v2/sha512" / code[:2] / code[2:4] / code[4:]
        cached.parent.mkdir(parents=True)
        cached.write_bytes(data)
        lock = {"lockfileVersion": 3, "packages": {"": {}, "node_modules/fixture": {
            "version": "1", "license": "MPL-2.0", "resolved": "https://registry.npmjs.org/fixture/-/fixture-1.tgz",
            "integrity": "sha512-" + base64.b64encode(hashed).decode()}}}
        return lock, cached

    def maven(self, inherited=False):
        folder = self.work / "fixture.group/lib/1/hash"
        folder.mkdir(parents=True)
        identity = '<parent><groupId>fixture.group</groupId><artifactId>parent</artifactId><version>1</version></parent>' if inherited else '<groupId>fixture.group</groupId><version>1</version>'
        pom = folder / "lib.pom"
        pom.write_text('<project xmlns="http://maven.apache.org/POM/4.0.0">' + identity + '<artifactId>lib</artifactId></project>', encoding="utf-8")
        report = self.work / "deps.txt"
        report.write_text('releaseRuntimeClasspath\n+--- fixture.group:lib:1\nBUILD SUCCESSFUL\n', encoding="utf-8")
        notices = {"components": [{"name": "fixture.group:lib", "version": "1", "licence": "Apache-2.0"}]}
        return report, notices, pom

    def test_public_repository_normalization(self):
        for url in ("git+ssh://git@github.com/owner/repo.git", "git+https://github.com/owner/repo.git", "https://github.com/owner/repo"):
            self.assertEqual(repository(url), "https://github.com/owner/repo")
        for url in ("file:///private", "https://github.com.evil.test/o/r", "https://token@github.com/o/r", "https://github.com/o/r/../secret", "https://github.com/../secret"):
            self.assertIsNone(repository(url))

    def test_exact_npm_head_from_integrity_verified_tarball(self):
        lock, _ = self.npm()
        result = npm_sources(lock, self.work)[0]
        self.assertEqual(result["declared_git_head"], "a" * 40)
        self.assertTrue(result["source_candidate"].endswith("/tree/" + "a" * 40))
        self.assertFalse(result["original_source_acquired"])

    def test_missing_npm_head_remains_a_gap(self):
        lock, _ = self.npm(None)
        result = npm_sources(lock, self.work)[0]
        self.assertIsNone(result["source_candidate"])
        self.assertIsNone(result["declared_git_head"])

    def test_mutated_tarball_is_not_provenance(self):
        lock, cached = self.npm()
        cached.write_bytes(b"tampered")
        with self.assertRaises(ValueError):
            npm_sources(lock, self.work)

    def test_registry_head_fills_gap_without_claiming_source_acquired(self):
        lock, _ = self.npm(None)
        registered = {"fixture": {"metadata": {"gitHead": "b" * 40}, "sha256": "c" * 64}}
        result = npm_sources(lock, self.work, registered)[0]
        self.assertEqual(result["declared_git_head"], "b" * 40)
        self.assertFalse(result["original_source_acquired"])

    def test_registry_and_tarball_head_conflict_is_rejected(self):
        lock, _ = self.npm()
        with self.assertRaises(ValueError):
            npm_sources(lock, self.work, {"fixture": {"metadata": {"gitHead": "b" * 40}, "sha256": "c" * 64}})

    def test_registry_metadata_integrity_and_snapshot_binding(self):
        lock, _ = self.npm()
        item = lock["packages"]["node_modules/fixture"]
        metadata = {"name": "fixture", "version": "1", "dist": {"integrity": item["integrity"], "tarball": item["resolved"]}}
        validate_metadata(metadata, "fixture", item)
        data = json.dumps(metadata).encode()
        filename = "a" * 64 + ".json"
        (self.work / filename).write_bytes(data)
        index = {"schema": 1, "project_commit": "b" * 40, "packages": [{"name": "fixture", "file": filename, "sha256": hashlib.sha256(data).hexdigest()}]}
        (self.work / "metadata-index.json").write_text(json.dumps(index), encoding="utf-8")
        self.assertEqual(set(registry_records(self.work, "b" * 40, lock)), {"fixture"})
        with self.assertRaises(ValueError):
            registry_records(self.work, "c" * 40, lock)
        (self.work / filename).write_bytes(b"tampered")
        with self.assertRaises(ValueError):
            registry_records(self.work, "b" * 40, lock)
        metadata["dist"]["integrity"] = "sha512-wrong"
        with self.assertRaises(ValueError):
            validate_metadata(metadata, "fixture", item)

    def test_collector_rejects_redirects_and_preserves_existing_directory(self):
        with self.assertRaises(ValueError):
            NoRedirect().redirect_request(None, None, None, None, None, None)
        marker = self.work / "owner.txt"
        marker.write_bytes(b"preserve")
        with self.assertRaises(ValueError):
            collect("HEAD", self.work)
        self.assertEqual(marker.read_bytes(), b"preserve")

    def test_parent_inherited_pom_identity(self):
        report, notices, _ = self.maven(inherited=True)
        result = maven_sources(report, self.work, notices)[0]
        self.assertIsNone(result["exact_scm_revision"])
        self.assertFalse(result["original_source_verified"])

    def test_partial_dependency_report_is_rejected(self):
        report, notices, _ = self.maven()
        report.write_text('releaseRuntimeClasspath\n+--- fixture.group:lib:1 FAILED\nBUILD SUCCESSFUL\n', encoding="utf-8")
        with self.assertRaises(ValueError):
            maven_sources(report, self.work, notices)

    def test_notice_drift_is_rejected(self):
        report, notices, _ = self.maven()
        notices["components"][0]["version"] = "2"
        with self.assertRaises(ValueError):
            maven_sources(report, self.work, notices)

    def test_wrong_pom_coordinate_is_rejected(self):
        report, notices, pom = self.maven()
        pom.write_text(pom.read_text().replace("<artifactId>lib", "<artifactId>other"), encoding="utf-8")
        with self.assertRaises(ValueError):
            maven_sources(report, self.work, notices)

    def test_proprietary_source_not_assumed(self):
        report, notices, _ = self.maven()
        notices["components"][0]["licence"] = "Android-SDK"
        self.assertIsNone(maven_sources(report, self.work, notices)[0]["source_archive_candidate"])

    def test_aapt_tree_preserves_namespace_boolean_and_hierarchy(self):
        tree = decode_tree('  E: manifest (line=1)\n    A: package="fixture" (Raw: "fixture")\n    E: application (line=2)\n      A: http://schemas.android.com/apk/res/android:debuggable(0x0101000f)=false\n')
        self.assertEqual(tree.get("package"), "fixture")
        self.assertEqual(tree.find("application").get(A + "debuggable"), "false")

    def test_duplicate_or_multiple_aapt_roots_rejected(self):
        for tree in ('E: manifest\n  A: package="one"\n  A: package="two"', 'E: manifest\nE: other'):
            with self.assertRaises(ValueError):
                decode_tree(tree)

    def test_certificate_requires_expected_identity_and_non_debug_subject(self):
        text = "Verifies\nSigner #1 certificate DN: CN=Fixture\nSigner #1 certificate SHA-256 digest: " + "a" * 64
        self.assertEqual(certificate(text, "a" * 64), "a" * 64)
        self.assertEqual(certificate(text.replace("\n", "\r\n"), "a" * 64), "a" * 64)
        for changed, expected in ((text, "b" * 64), (text.replace("CN=Fixture", "CN=Android Debug"), "a" * 64),
                                  (text + "\nSigner #2 certificate SHA-256 digest: " + "a" * 64, "a" * 64)):
            with self.assertRaises(ValueError):
                certificate(changed, expected)

    def test_version_binding(self):
        root = ET.Element("manifest", {A + "versionCode": "1", A + "versionName": "0.1.0"})
        version_policy(root, 'versionCode = 1\nversionName = "0.1.0"')
        root.set(A + "versionName", "0.1.0-debug")
        with self.assertRaises(ValueError):
            version_policy(root, 'versionCode = 1\nversionName = "0.1.0"')

    def test_backup_resource_alias_or_qualified_selection_rejected(self):
        text = 'resource 0x1 xml/backup_rules\n  () (file) res/xml/kept.xml type=XML\n'
        self.assertEqual(resource_path(text, "0x1", "backup_rules"), "res/xml/kept.xml")
        for changed in (text + '  (v31) (file) res/xml/other.xml type=XML\n', text.replace("res/xml/kept.xml", "res/../private.xml")):
            with self.assertRaises(ValueError):
                resource_path(changed, "0x1", "backup_rules")

    def test_binary_resource_identity_reuses_release_manifest_policy(self):
        path = ROOT / "app/build/intermediates/merged_manifests/release/processReleaseManifest/AndroidManifest.xml"
        root = ET.parse(path).getroot()
        app = root.find("application")
        app.set(A + "fullBackupContent", "@0x1")
        app.set(A + "dataExtractionRules", "@0x2")
        resources = 'resource 0x1 xml/backup_rules\n  () (file) res/xml/backup_rules.xml type=XML\nresource 0x2 xml/data_extraction_rules\n  () (file) res/xml/data_extraction_rules.xml type=XML\n'
        images = next(p for p in app.findall("provider") if p.get(A + "name") == "androidx.core.content.FileProvider")
        images.find("meta-data").set(A + "resource", "@0x3")
        resources += 'resource 0x3 xml/copied_images\n  () (file) res/xml/copied_images.xml type=XML\n'
        read = lambda name: ET.parse(ROOT / "app/src/main" / name).getroot()
        manifest_policy(copy.deepcopy(root), resources, read)
        app.set(A + "usesCleartextTraffic", "true")
        with self.assertRaises(ValueError):
            manifest_policy(root, resources, read)

    def archive(self, **changes):
        payload = {"assets/fixture.txt": b"baseline", "assets/omni.ja": b"engine", "classes.dex": b"synthetic", "lib/arm64-v8a/libfixture.so": b"synthetic"}
        payload.update(changes)
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            for name, content in payload.items():
                archive.writestr(name, content)
        return stream.getvalue()

    def test_packaged_asset_identity_and_abi(self):
        files = {"app/src/main/assets/fixture.txt": b"baseline"}
        self.assertEqual(apk_assets(self.archive(), files, b"engine"), 2)
        for changes in ({"assets/fixture.txt": b"tampered"}, {"assets/shield/update/extra.txt": b"debug"}, {"lib/x86/libfixture.so": b"other"}):
            with self.assertRaises(ValueError):
                apk_assets(self.archive(**changes), files, b"engine")

    def test_bug060_generated_art_profile_pair_only(self):
        files = {"app/src/main/assets/fixture.txt": b"baseline"}
        pair = {"assets/dexopt/baseline.prof": b"pro\x00010\x00x", "assets/dexopt/baseline.profm": b"prm\x00002\x00x"}
        self.assertEqual(apk_assets(self.archive(**pair), files, b"engine"), 4)
        for changes in ({"assets/dexopt/baseline.prof": pair["assets/dexopt/baseline.prof"]},
                        {**pair, "assets/dexopt/baseline.prof": b"zip\x00payload"},
                        {**pair, "assets/dexopt/baseline.profm": b""},
                        {**pair, "assets/dexopt/other.prof": b"pro\x00010\x00x"}):
            with self.assertRaises(ValueError):
                apk_assets(self.archive(**changes), files, b"engine")

    def test_r8_records_require_r8_and_app_mapping(self):
        for name in ("mapping.txt", "configuration.txt", "usage.txt"):
            (self.work / name).write_text("fixture", encoding="utf-8")
        with self.assertRaises(ValueError):
            r8_records(self.work)
        (self.work / "mapping.txt").write_text('# compiler: R8\n# compiler_version: 9\ncom.voidhorizon.browser.Fixture -> a.b:\n', encoding="utf-8")
        self.assertEqual(set(r8_records(self.work)), {"mapping.txt", "configuration.txt", "usage.txt"})

    def test_wrong_apk_digest_stops_before_sdk_or_git(self):
        fixture = self.work / "not-an-apk.zip"
        fixture.write_bytes(b"synthetic")
        def forbidden(_):
            self.fail("SDK command must not run")
        with self.assertRaises(ValueError):
            inspect(fixture, "0" * 64, "a" * 64, "HEAD", self.work, self.work, self.work, self.work, run=forbidden)


if __name__ == "__main__":
    unittest.main()
