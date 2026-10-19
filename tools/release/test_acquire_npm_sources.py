"""Source acquisition trust/path/bounds/correspondence tests; disposable host fixtures only."""
import gzip
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import acquire_npm_sources as acquire
from source_bundle import ROOT, digest, json_bytes

HEAD = "a" * 40
REPO = "https://github.com/fixture/repo"
PREFIX = "repo-" + HEAD
PACKAGE = {"name": "fixture", "version": "1", "licence": "MIT", "repository": REPO,
           "declared_git_head": HEAD, "repository_directory": None, "build_only": False}
MANIFEST = json_bytes({"name": "fixture", "version": "1", "license": "MIT", "scripts": {"build": "never-run"}})


def archive(entries=None):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:gz") as tar:
        for path, content, kind in entries or [("package.json", MANIFEST, "file"), ("LICENSE", b"licence", "file")]:
            member = tarfile.TarInfo(path if path.startswith("!") else PREFIX + "/" + path)
            member.name = member.name.removeprefix("!")
            if kind == "file":
                member.size = len(content)
                tar.addfile(member, io.BytesIO(content))
            else:
                member.type = {"symlink": tarfile.SYMTYPE, "hardlink": tarfile.LNKTYPE, "fifo": tarfile.FIFOTYPE}[kind]
                member.linkname = content
                tar.addfile(member)
    return stream.getvalue()


class AcquisitionTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="upstream-test-", dir=ROOT / "logs")
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)

    def test_regular_files_hashes_and_licences_retained(self):
        data = archive()
        report = acquire.repository_report(data, REPO, HEAD, [PACKAGE], {"fixture": {"LICENSE": b"licence"}})
        self.assertEqual(report["archive_sha256"], digest(data))
        self.assertEqual(report["file_count"], 2)
        pkg = report["packages"][0]
        self.assertTrue(pkg["manifest_version_matches"] and pkg["manifest_licence_matches"])
        self.assertEqual(pkg["source_build_recipe"]["scripts"], {"build": "never-run"})
        self.assertEqual(pkg["published_licences"][0]["identical_repository_files"], ["LICENSE"])
        self.assertTrue(pkg["build_correspondence"].startswith("NOT BUILT"))

    def test_archive_root_must_match_pinned_revision(self):
        with self.assertRaisesRegex(ValueError, "root differs"):
            acquire.inspect_archive(archive([("!repo-wrong/package.json", MANIFEST, "file")]), REPO, HEAD)

    def test_traversal_absolute_controls_and_windows_separators_refused(self):
        for path in ("../escape", "x/../../escape", "!/absolute", "x\\escape", "x:stream", "x/./f", "x//f", "x\nf"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                acquire.inspect_archive(archive([(path, b"x", "file")]), REPO, HEAD)

    def test_duplicate_member_refused(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            acquire.inspect_archive(archive([("x", b"a", "file"), ("x", b"b", "file")]), REPO, HEAD)

    def test_links_are_recorded_without_dereference(self):
        files, links = acquire.inspect_archive(archive([("src/x", "../LICENSE", "symlink"), ("LICENSE", b"ok", "file")]), REPO, HEAD)
        self.assertNotIn("src/x", files)
        self.assertEqual(links[0]["target"], "../LICENSE")

    def test_escaping_symlinks_and_hardlinks_refused(self):
        for target, kind in (("../../escape", "symlink"), ("/outside", "symlink"), ("other/file", "hardlink")):
            with self.subTest(target=target), self.assertRaises(ValueError):
                acquire.inspect_archive(archive([("link", target, kind)]), REPO, HEAD)

    def test_special_member_refused(self):
        with self.assertRaisesRegex(ValueError, "special"):
            acquire.inspect_archive(archive([("fifo", "", "fifo")]), REPO, HEAD)

    def test_member_size_and_count_bounds(self):
        with patch.object(acquire, "FILE_LIMIT", 2), self.assertRaisesRegex(ValueError, "member exceeds"):
            acquire.inspect_archive(archive(), REPO, HEAD)
        with patch.object(acquire, "MEMBER_LIMIT", 1), self.assertRaisesRegex(ValueError, "Too many"):
            acquire.inspect_archive(archive(), REPO, HEAD)

    def test_compressed_and_total_expansion_bounds(self):
        with patch.object(acquire, "COMPRESSED_LIMIT", 2), self.assertRaisesRegex(ValueError, "compressed"):
            acquire.inspect_archive(archive(), REPO, HEAD)
        with patch.object(acquire, "EXPANDED_LIMIT", 50), self.assertRaisesRegex(ValueError, "Expanded TAR"):
            acquire.inspect_archive(archive(), REPO, HEAD)

    def test_gzip_metadata_bomb_bounded_before_tar_parse(self):
        bomb = gzip.compress(b"x" * 10000)
        with patch.object(acquire, "EXPANDED_LIMIT", 100), self.assertRaisesRegex(ValueError, "Expanded TAR"):
            acquire.inspect_archive(bomb, REPO, HEAD)

    def test_gzip_footer_corruption_is_refused(self):
        data = bytearray(archive())
        data[-8] ^= 1
        with self.assertRaises(OSError):
            acquire.inspect_archive(bytes(data), REPO, HEAD)

    def response(self, body, declared="0", status=200):
        response = MagicMock()
        response.__enter__.return_value = response
        response.status = status
        response.headers = {"Content-Length": declared}
        response.read.side_effect = [body, b""]
        opener = MagicMock()
        opener.open.return_value = response
        return opener

    def test_fetch_uses_bounded_unauthenticated_https_request(self):
        opener = self.response(b"archive")
        with patch.object(acquire.urllib.request, "build_opener", return_value=opener):
            self.assertEqual(acquire.fetch("https://codeload.github.com/fixture/repo/tar.gz/" + HEAD), b"archive")
        request = opener.open.call_args.args[0]
        self.assertNotIn("Authorization", request.headers)
        self.assertNotIn("Cookie", request.headers)
        self.assertEqual(opener.open.call_args.kwargs["timeout"], 20)

    def test_fetch_content_length_and_stream_size_bounds(self):
        for declared in ("3", "0"):
            with patch.object(acquire, "COMPRESSED_LIMIT", 2), patch.object(acquire.urllib.request, "build_opener", return_value=self.response(b"big", declared)), self.assertRaisesRegex(ValueError, "compressed bound"):
                acquire.fetch("https://codeload.github.com/fixture/repo/tar.gz/" + HEAD)

    def test_fetch_deadline_and_http_failure(self):
        with patch.object(acquire.urllib.request, "build_opener", return_value=self.response(b"x", status=500)), self.assertRaisesRegex(ValueError, "HTTP"):
            acquire.fetch("https://codeload.github.com/fixture/repo/tar.gz/" + HEAD)
        with patch.object(acquire.urllib.request, "build_opener", return_value=self.response(b"x")), patch.object(acquire.time, "monotonic", side_effect=[0, 121]), self.assertRaisesRegex(ValueError, "deadline"):
            acquire.fetch("https://codeload.github.com/fixture/repo/tar.gz/" + HEAD)

    def test_declared_directory_does_not_fall_back_to_other_package(self):
        pkg = {**PACKAGE, "repository_directory": "missing"}
        result = acquire.package_report(pkg, {"package.json": MANIFEST}, {})
        self.assertIsNone(result["source_manifest"])
        self.assertFalse(result["manifest_version_matches"])

    def test_ambiguous_manifests_and_version_licence_drift_remain_gaps(self):
        result = acquire.package_report(PACKAGE, {"a/package.json": MANIFEST, "b/package.json": MANIFEST}, {})
        self.assertIsNone(result["source_manifest"])
        changed = json_bytes({"name": "fixture", "version": "2", "license": "different"})
        result = acquire.package_report(PACKAGE, {"package.json": changed}, {})
        self.assertFalse(result["manifest_version_matches"])
        self.assertFalse(result["manifest_licence_matches"])

    def test_raw_source_exact_match_and_mismatch_are_distinct(self):
        result = acquire.package_report(PACKAGE, {"package.json": MANIFEST, "index.ts": b"original"}, {"index.ts": b"changed"})
        self.assertEqual(result["content_summary"], {"MATCH": 0, "DIFFERENT": 1, "MISSING": 0})
        result = acquire.package_report(PACKAGE, {"package.json": MANIFEST, "index.ts": b"original"}, {"index.ts": b"original"})
        self.assertEqual(result["content_summary"]["MATCH"], 1)

    def test_sourcemap_embedded_content_resolves_against_package_root(self):
        pkg = {**PACKAGE, "repository_directory": "packages/fixture"}
        files = {"packages/fixture/package.json": MANIFEST, "packages/fixture/src/index.ts": b"source"}
        mapping = json_bytes({"sources": ["../src/index.ts"], "sourcesContent": ["source"]})
        result = acquire.package_report(pkg, files, {"dist/index.js.map": mapping})
        self.assertEqual(result["content_summary"]["MATCH"], 1)

    def test_sourcemap_reference_without_content_does_not_claim_match(self):
        files = {"package.json": MANIFEST, "src/index.ts": b"source"}
        result = acquire.package_report(PACKAGE, files, {"dist/index.js.map": json_bytes({"sources": ["../src/index.ts"]})})
        self.assertEqual(result["content_summary"]["MATCH"], 0)
        self.assertTrue(result["source_map_references"][0]["present"])
        self.assertEqual(result["unresolved_source_maps"][0]["reason"], "no embedded content; reference only")

    def test_sourcemap_escape_and_external_url_remain_unresolved(self):
        mapping = json_bytes({"sources": ["../../escape", "https://host/source"], "sourcesContent": ["x", "x"]})
        result = acquire.package_report(PACKAGE, {"package.json": MANIFEST}, {"index.js.map": mapping})
        self.assertEqual(len(result["unresolved_source_maps"]), 2)
        self.assertFalse(result["source_content_checks"])

    def test_malformed_map_content_count_refused(self):
        with self.assertRaisesRegex(ValueError, "content count"):
            acquire.package_report(PACKAGE, {"package.json": MANIFEST}, {"x.map": json_bytes({"sources": ["x"], "sourcesContent": []})})

    def test_inventory_trusted_hash_required_before_git_or_network(self):
        path = self.work / "inventory.json"
        path.write_bytes(b"{}")
        with patch.object(acquire, "snapshot") as git, patch.object(acquire, "fetch") as network:
            with self.assertRaisesRegex(ValueError, "Inventory hash"):
                acquire.run(path, "0" * 64, self.work / "output", self.work)
            git.assert_not_called()
            network.assert_not_called()
        self.assertFalse((self.work / "output").exists())

    def fixture_plan(self, mutation=None):
        pkg = {**PACKAGE, "published_integrity": "sha512-fixture", "published_tarball_sha256": ""}
        published = io.BytesIO()
        with tarfile.open(fileobj=published, mode="w:gz") as tar:
            member = tarfile.TarInfo("package/package.json")
            member.size = len(MANIFEST)
            tar.addfile(member, io.BytesIO(MANIFEST))
        raw = published.getvalue()
        pkg["published_tarball_sha256"] = digest(raw)
        if mutation:
            pkg.update(mutation)
        data = json_bytes({"schema": 1, "project_commit": HEAD, "npm": [pkg]})
        path = self.work / "inventory.json"
        path.write_bytes(data)
        item = {"name": "fixture", "version": "1", "licence": "MIT", "integrity": "sha512-fixture", "build_only": False, "archive_path": "fixture.tgz"}
        return path, digest(data), item, raw

    def test_repository_injection_and_revision_and_tarball_drift_refused(self):
        for mutation in ({"repository": "https://github.com.evil/x/y"}, {"declared_git_head": "main"},
                         {"repository_directory": "../outside"}, {"version": "other"}, {"published_tarball_sha256": "0" * 64}):
            path, hashed, item, raw = self.fixture_plan(mutation)
            with self.subTest(mutation=mutation), patch.object(acquire, "snapshot", return_value=(HEAD, {"tools/shield/package-lock.json": b"{}"})), patch.object(acquire, "npm_inputs", return_value=({"fixture.tgz": raw}, [item])):
                with self.assertRaises(ValueError):
                    acquire.plan(path, hashed, self.work)

    def test_complete_acquisition_then_offline_repeat_and_tamper_rejection(self):
        data = archive()
        out = self.work / "output"
        planned = (HEAD, {(REPO, HEAD): [PACKAGE]}, {"fixture": {"LICENSE": b"licence"}})
        with patch.object(acquire, "plan", return_value=planned), patch.object(acquire, "fetch", return_value=data) as network:
            result = acquire.run(self.work / "unused", "x", out, self.work)
            original = (out / "source-index.json").read_bytes()
            repeated = acquire.run(self.work / "unused", "x", out, self.work, offline=True, source_index_sha256=digest(original))
            self.assertEqual(result, repeated)
            self.assertEqual(network.call_count, 1)
            target = out / result["repositories"][0]["archive_file"]
            target.write_bytes(archive([("package.json", MANIFEST, "file"), ("LICENSE", b"changed", "file")]))
            with self.assertRaisesRegex(ValueError, "Offline evidence differs"):
                acquire.run(self.work / "unused", "x", out, self.work, offline=True, source_index_sha256=digest(original))
            self.assertEqual((out / "source-index.json").read_bytes(), original)

    def test_offline_index_requires_trusted_hash_before_inspection(self):
        out = self.work / "output"
        out.mkdir()
        (out / "source-index.json").write_bytes(b"{}")
        with patch.object(acquire, "plan") as planned:
            with self.assertRaisesRegex(ValueError, "Trusted source index"):
                acquire.run(self.work / "unused", "x", out, self.work, offline=True, source_index_sha256="0" * 64)
            planned.assert_not_called()

    def test_existing_output_and_outside_logs_refused_before_fetch(self):
        with patch.object(acquire, "fetch") as network:
            for output in (self.work, ROOT / "forbidden"):
                with self.assertRaises(ValueError):
                    acquire.run(self.work / "unused", "x", output, self.work)
            network.assert_not_called()

    def test_failed_archive_does_not_publish_partial_evidence(self):
        out = self.work / "output"
        planned = (HEAD, {(REPO, HEAD): [PACKAGE]}, {"fixture": {}})
        with patch.object(acquire, "plan", return_value=planned), patch.object(acquire, "fetch", return_value=b"not gzip"):
            with self.assertRaises((OSError, tarfile.TarError)):
                acquire.run(self.work / "unused", "x", out, self.work)
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
