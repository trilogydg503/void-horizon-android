"""Maven source / Gecko provenance tests: synthetic host fixtures plus Mozilla's real signed POM."""
import datetime
import hashlib
import io
import json
import lzma
import struct
import tarfile
import tempfile
import unittest
import urllib.error
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import acquire_maven_sources as maven
import gecko_provenance as gecko
import upstream_fetch
from source_bundle import ROOT, digest

FIXTURES = Path(__file__).resolve().parent / "fixtures/gecko"


def utf8(text):
    raw = text.encode()
    return b"\x01" + struct.pack(">H", len(raw)) + raw


def class_bytes(source="Foo.kt", name="pkg/Foo"):
    """Minimal valid class file: Object superclass, no members, optional SourceFile attribute."""
    pool = [utf8(name), b"\x07\x00\x01", utf8("java/lang/Object"), b"\x07\x00\x03",
            b"\x05" + b"\x00" * 8, utf8("SourceFile"), utf8(source or "unused")]  # long takes two slots
    body = struct.pack(">HHHH", 0x21, 2, 4, 0) + struct.pack(">HH", 0, 0)
    attributes = struct.pack(">H", 1) + struct.pack(">HIH", 7, 2, 8) if source else struct.pack(">H", 0)
    return b"\xca\xfe\xba\xbe" + struct.pack(">HHH", 0, 52, 9) + b"".join(pool) + body + attributes


def zip_bytes(entries, mode=None):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        for name, content in entries.items():
            info = zipfile.ZipInfo(name)
            if mode is not None:
                info.external_attr = mode << 16
            archive.writestr(info, content)
    return stream.getvalue()


class ClassFileTest(unittest.TestCase):
    def test_source_attribute_found_absent_and_malformed(self):
        self.assertEqual(maven.source_file(class_bytes("Foo.kt")), "Foo.kt")
        self.assertIsNone(maven.source_file(class_bytes(None)))
        for broken in (b"nope", class_bytes()[:20], b"\xca\xfe\xba\xbe" + b"\x00\x00\x00\x34\x00\x02\x63"):
            with self.subTest(broken=broken[:8]), self.assertRaises(ValueError):
                maven.source_file(broken)

    def test_aar_reads_classes_and_libs_but_skips_module_info(self):
        classes = zip_bytes({"pkg/Foo.class": class_bytes(), "module-info.class": b"x", "META-INF/versions/9/pkg/Bar.class": class_bytes("Bar.java", "pkg/Bar")})
        aar = zip_bytes({"classes.jar": classes, "libs/extra.jar": zip_bytes({"q/Q.class": class_bytes("Q.java", "q/Q")}), "res/x.xml": b"<x/>"})
        self.assertEqual(maven.binary_classes(aar, "aar"), {"pkg/Foo.class": "Foo.kt", "pkg/Bar.class": "Bar.java", "q/Q.class": "Q.java"})

    def test_correspondence_categories(self):
        classes = {"a/b/One.class": "One.kt", "a/b/One$1.class": "One.kt", "a/b/Two.class": "Two.java",
                   "a/b/Three$$inlined$sortedBy$1.class": "Comparisons.kt", "a/b/Four.class": "Four.java", "a/b/Five.class": None}
        sources = {"commonMain/a/b/One.kt": 1, "flat/Two.java": 1}
        result = maven.correspondence(classes, sources)
        self.assertEqual((result["declared_source_files"], result["matched_path"], result["matched_name_only"],
                          result["inlined_from_elsewhere"], result["missing"], result["classes_without_source_attribute"]), (4, 1, 1, 1, 1, 1))
        self.assertEqual(result["missing_paths"], ["a/b/Four.java"])


class ZipSafetyTest(unittest.TestCase):
    def test_unsafe_names_duplicates_links_and_bounds(self):
        # (zipfile itself rewrites "\" to "/" in entry names on Windows, so no backslash case here.)
        for name in ("../x", "/abs", "c:x", "a/./b", "aux.txt"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                maven.zip_members(zip_bytes({name: b"x"}))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            maven.zip_members(zip_bytes({"A.java": b"1", "a.java": b"2"}))
        with self.assertRaisesRegex(ValueError, "Link/special"):
            maven.zip_members(zip_bytes({"link": b"target"}, mode=0o120777))
        with patch.object(maven, "ENTRY_LIMIT", 1), self.assertRaisesRegex(ValueError, "Too many"):
            maven.zip_members(zip_bytes({"a": b"1", "b": b"2"}))
        with self.assertRaisesRegex(ValueError, "expands|size"):
            maven.zip_members(zip_bytes({"a": b"x" * 100}), limit=50)

    def test_crc_corruption_refused(self):
        data = bytearray(zip_bytes({"a.txt": b"hello world"}))
        data[data.index(b"hello")] ^= 1
        with self.assertRaises(ValueError):
            maven.zip_members(bytes(data))


class MavenIdentityTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="maven-test-", dir=ROOT / "logs")
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def module(self, files):
        (self.folder / "h").mkdir(exist_ok=True)
        (self.folder / "h/m.module").write_text(json.dumps({"variants": [{"files": files}]}), encoding="utf-8")

    def test_module_metadata_names_and_hashes(self):
        self.module([{"name": "ui.aar", "url": "ui-android-1.0.aar", "sha256": "ab"}])
        self.assertEqual(maven.remote_binary_name(self.folder, "ui.aar", "ui-android", "1.0", "ab"), "ui-android-1.0.aar")
        with self.assertRaisesRegex(ValueError, "differs from Gradle module"):
            maven.remote_binary_name(self.folder, "ui.aar", "ui-android", "1.0", "cd")
        self.module([{"name": "g.jar", "url": "g-2.jar"}])  # publisher omitted hashes
        self.assertEqual(maven.remote_binary_name(self.folder, "g.jar", "g", "2", "zz"), "g-2.jar")
        for url in ("../g-2.jar", "other-2.jar", "g-2.jar?x"):
            self.module([{"name": "g.jar", "url": url}])
            with self.subTest(url=url), self.assertRaises(ValueError):
                maven.remote_binary_name(self.folder, "g.jar", "g", "2", "zz")

    def test_plain_or_unlisted_artifact_uses_standard_name_only(self):
        self.module([{"name": "other.jar", "url": "x-1.jar"}])
        self.assertEqual(maven.remote_binary_name(self.folder, "x-1.aar", "x", "1", "zz"), "x-1.aar")
        with self.assertRaisesRegex(ValueError, "Unexpected cached"):
            maven.remote_binary_name(self.folder, "renamed.aar", "x", "1", "zz")

    def test_checksum_sidecars(self):
        self.assertEqual(maven.sidecar(b"ABCDEF0123456789abcdef0123456789abcdef01  file.jar\n", 40), "abcdef0123456789abcdef0123456789abcdef01")
        self.assertIsNone(maven.sidecar(None, 40))
        for bad in (b"", b"zz", b"<html>"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                maven.sidecar(bad, 40)

    def entry(self, binary):
        return {"coordinate": "g:a", "version": "1", "licence": "Apache-2.0", "state": "BINARY", "binary": "a-1.jar",
                "binary_kind": "jar", "binary_sha1": hashlib.sha1(binary).hexdigest(), "binary_sha256": digest(binary),
                "_binary_data": binary, "_url": "https://repo.maven.apache.org/maven2/g/a/1/a-1-sources.jar",
                "_binary_sha1_url": "https://repo.maven.apache.org/maven2/g/a/1/a-1.jar.sha1"}

    def obtain(self, values):
        return lambda name, url, limit, optional: values.get(name.split("--1", 1)[1])

    def test_module_report_binds_source_and_binary_checksums(self):
        binary = zip_bytes({"pkg/Foo.class": class_bytes()})
        sources = zip_bytes({"pkg/Foo.kt": b"class Foo", "META-INF/LICENSE.txt": b"licence"})
        good = {"-sources.jar": sources, "-sources.jar.sha1": hashlib.sha1(sources).hexdigest().encode(),
                "-sources.jar.asc": b"sig", "-binary.sha1": hashlib.sha1(binary).hexdigest().encode()}
        report = maven.module_report(self.entry(binary), self.obtain(good))
        self.assertEqual(report["correspondence"]["matched_path"], 1)
        self.assertEqual(report["repository_sha256"], "NOT PUBLISHED")
        self.assertEqual(report["licence_files"][0]["path"], "META-INF/LICENSE.txt")
        self.assertTrue(report["signature_verification"].startswith("NOT VERIFIED"))
        for change, message in (({"-sources.jar.sha1": b"0" * 40}, "Source JAR differs"), ({"-sources.jar.sha1": None}, "no SHA-1 for source"),
                                ({"-binary.sha1": b"0" * 40}, "binary differs"), ({"-binary.sha1": None}, "no SHA-1 for shipped"),
                                ({"-sources.jar.sha256": b"0" * 64}, "Source JAR differs")):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, message):
                maven.module_report(self.entry(binary), self.obtain({**good, **change}))

    def test_empty_binary_fetches_no_sources(self):
        binary = zip_bytes({"META-INF/MANIFEST.MF": b"Manifest-Version: 1.0\n"})
        calls = []
        def obtain(name, url, limit, optional):
            calls.append(name)
            return hashlib.sha1(binary).hexdigest().encode()
        report = maven.module_report(self.entry(binary), obtain)
        self.assertTrue(report["state"].startswith("EMPTY BINARY"))
        self.assertEqual(calls, ["g--a--1-binary.sha1"])

    def test_inventory_hash_is_checked_first(self):
        inventory = self.folder / "inventory.json"
        inventory.write_text("{}", encoding="utf-8")
        for value in (None, "0" * 64):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "Trusted inventory|differs"):
                maven.plan(inventory, value, self.folder)

    def test_output_location_and_offline_index_hash(self):
        with self.assertRaisesRegex(ValueError, "under project logs"):
            maven.run(self.folder / "inventory.json", "0" * 64, ROOT / "elsewhere", self.folder)
        with self.assertRaisesRegex(ValueError, "new output directory"):
            maven.run(self.folder / "inventory.json", "0" * 64, self.folder, self.folder)
        with self.assertRaises((ValueError, OSError)):
            maven.run(self.folder / "inventory.json", "0" * 64, self.folder, self.folder, offline=True, index_sha256="0" * 64)


class FetchTest(unittest.TestCase):
    HOSTS = {"repo.maven.apache.org"}

    def test_url_policy(self):
        upstream_fetch.check_url("https://repo.maven.apache.org/maven2/a.jar", self.HOSTS)
        for url in ("http://repo.maven.apache.org/a", "https://evil.example/a", "https://repo.maven.apache.org:444/a",
                    "https://u:p@repo.maven.apache.org/a", "https://repo.maven.apache.org/a?x=1", "https://repo.maven.apache.org/a/../b"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                upstream_fetch.check_url(url, self.HOSTS)

    def test_redirects_only_between_reviewed_hosts_same_path(self):
        handler = upstream_fetch._Redirects({"hg.mozilla.org": "hg-edge.mozilla.org"})
        request = SimpleNamespace(full_url="https://hg.mozilla.org/x/json-rev/a")
        with patch("urllib.request.HTTPRedirectHandler.redirect_request", return_value="ok"):
            self.assertEqual(handler.redirect_request(request, None, 302, "", {}, "https://hg-edge.mozilla.org/x/json-rev/a"), "ok")
            for target in ("https://evil.example/x/json-rev/a", "https://hg-edge.mozilla.org/other", "http://hg-edge.mozilla.org/x/json-rev/a"):
                with self.subTest(target=target), self.assertRaises(ValueError):
                    handler.redirect_request(request, None, 302, "", {}, target)

    def response(self, chunks, declared=None):
        response = MagicMock()
        response.__enter__.return_value = response
        response.status = 200
        response.headers = {"Content-Length": declared} if declared else {}
        response.read.side_effect = list(chunks) + [b""]
        return response

    def test_size_deadline_and_404(self):
        url = "https://repo.maven.apache.org/maven2/a.jar"
        with patch.object(upstream_fetch, "_open", return_value=self.response([b"abc"])):
            self.assertEqual(upstream_fetch.fetch(url, 10, self.HOSTS), b"abc")
        with patch.object(upstream_fetch, "_open", return_value=self.response([b"abc"], "999")), self.assertRaisesRegex(ValueError, "exceeds"):
            upstream_fetch.fetch(url, 10, self.HOSTS)
        with patch.object(upstream_fetch, "_open", return_value=self.response([b"x" * 6, b"x" * 6])), self.assertRaisesRegex(ValueError, "exceeds"):
            upstream_fetch.fetch(url, 10, self.HOSTS)
        with patch.object(upstream_fetch, "_open", return_value=self.response([b"a", b"b"])), \
             patch.object(upstream_fetch.time, "monotonic", side_effect=[0, 0, 500, 500]), self.assertRaisesRegex(ValueError, "deadline"):
            upstream_fetch.fetch(url, 10, self.HOSTS)
        missing = urllib.error.HTTPError(url, 404, "nf", {}, None)
        with patch.object(upstream_fetch, "_open", side_effect=missing):
            self.assertIsNone(upstream_fetch.fetch(url, 10, self.HOSTS, missing_ok=True))
            with self.assertRaisesRegex(ValueError, "HTTP 404"):
                upstream_fetch.fetch(url, 10, self.HOSTS)

    def test_large_download_needs_new_logs_path(self):
        with self.assertRaisesRegex(ValueError, "new path under logs"):
            upstream_fetch.fetch_to_file("https://repo.maven.apache.org/a", ROOT / "README.md", 10, self.HOSTS, 10)


class GeckoSignatureTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="gecko-test-", dir=ROOT / "logs")
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)

    def status(self, lines, code=0):
        return SimpleNamespace(returncode=code, stdout=("\n".join("[GNUPG:] " + l for l in lines) + "\n").encode(), stderr=b"")

    def valid(self, subkey=gecko.SUBKEY, primary=gecko.PRIMARY, hash_algo="10"):
        return f"VALIDSIG {subkey} 2026-10-07 1791410367 0 4 0 1 {hash_algo} 00 {primary}"

    def check(self, result):
        data = self.work / "data"
        data.write_bytes(b"x")
        (self.work / "ring.gpg").write_bytes(b"k")
        with patch.object(gecko.subprocess, "run", return_value=result):
            return gecko.verify_signature(Path("gpgv"), self.work / "ring.gpg", b"sig", data, self.work)

    def test_status_parsing_pins_primary_and_subkey(self):
        self.assertEqual(self.check(self.status(["GOODSIG 678E455D76767AA3 Mozilla", self.valid()]))["hash"], "SHA512")
        for lines, code in (([self.valid()], 0), (["GOODSIG x", self.valid()], 1),
                            (["GOODSIG x", self.valid(subkey="A" * 40)], 0), (["GOODSIG x", self.valid(primary="B" * 40)], 0),
                            (["GOODSIG x", "REVKEYSIG x", self.valid()], 0), (["GOODSIG x", "EXPKEYSIG x", self.valid()], 0),
                            (["GOODSIG x", self.valid(hash_algo="2")], 0), (["GOODSIG x"], 0)):
            with self.subTest(lines=lines, code=code), self.assertRaises(ValueError):
                self.check(self.status(lines, code))

    def test_dearmor_and_release_tags(self):
        armored = "intro text\n-----BEGIN PGP PUBLIC KEY BLOCK-----\nComment: x\n\nAAEC\nAwQ=\n=abcd\n-----END PGP PUBLIC KEY BLOCK-----\n"
        self.assertEqual(gecko.dearmor(armored), bytes([0, 1, 2, 3, 4]))
        with self.assertRaises(ValueError):
            gecko.dearmor("no key here")
        self.assertEqual(gecko.release_from_tag("FIREFOX_158_0_BUILD2"), "158.0")
        self.assertEqual(gecko.release_from_tag("FIREFOX_158_0_1_BUILD1"), "158.0.1")
        for tag in ("FIREFOX_158_BUILD", "FIREFOX-ANDROID_158_0_RELEASE", "FIREFOX_158_0_RELEASE"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                gecko.release_from_tag(tag)

    @unittest.skipUnless(gecko.default_gpgv().is_file() and datetime.date.today() < datetime.date(2028, 8, 5),
                         "needs gpgv; pinned Mozilla subkey expires 2028-08-05")
    def test_real_mozilla_signature_and_one_byte_tamper(self):
        keyring = self.work / "ring.gpg"
        keyring.write_bytes(gecko.dearmor((FIXTURES / "mozilla-release-KEY.txt").read_text(encoding="ascii")))
        pom = FIXTURES / "geckoview-158.0.20261007201254.pom"
        signature = (FIXTURES / "geckoview-158.0.20261007201254.pom.asc").read_bytes()
        result = gecko.verify_signature(gecko.default_gpgv(), keyring, signature, pom, self.work)
        self.assertEqual((result["primary_key"], result["signing_subkey"]), (gecko.PRIMARY, gecko.SUBKEY))
        tampered = bytearray(pom.read_bytes())
        tampered[tampered.index(b"eb9a6e3a")] ^= 1
        copy = self.work / "tampered.pom"
        copy.write_bytes(bytes(tampered))
        with self.assertRaisesRegex(ValueError, "did not verify"):
            gecko.verify_signature(gecko.default_gpgv(), keyring, signature, copy, self.work)


class GeckoSourceScanTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="gecko-scan-", dir=ROOT / "logs")
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)

    def tarball(self, entries):
        path = self.work / "src.tar.xz"
        with lzma.open(path, "wb") as stream, tarfile.open(fileobj=stream, mode="w|") as tar:
            for name, content in entries:
                member = tarfile.TarInfo(name)
                if name == ".":
                    member.type = tarfile.DIRTYPE
                    tar.addfile(member)
                    continue
                member.size = len(content)
                tar.addfile(member, io.BytesIO(content))
        return path

    def test_root_stamp_and_comparisons(self):
        path = self.tarball([(".", b""), ("firefox-158.0/sourcestamp.txt", b"20261007201254\nhttps://example/rev\n"),
                             ("firefox-158.0/a/Same.java", b"same"), ("firefox-158.0/third/a/Same.java", b"other"),
                             ("firefox-158.0/a/Diff.java", b"new"), ("firefox-158.0/aidl/I.aidl", b"interface"),
                             ("firefox-158.0/xa/Same.java", b"not a path-component suffix")])
        scan, found, seen = gecko.scan_source(path, "158.0", {"a/Same.java": digest(b"same"), "a/Diff.java": digest(b"old"), "a/Gone.java": "x"},
                                              frozenset({"aidl/I.aidl", "aidl/Missing.aidl"}))
        self.assertEqual(scan["members"], 7)
        self.assertTrue(scan["sourcestamp"].startswith("20261007201254"))
        self.assertEqual(sorted(found["a/Same.java"]), [("a/Same.java", digest(b"same")), ("third/a/Same.java", digest(b"other"))])
        self.assertEqual(found["a/Diff.java"], [("a/Diff.java", digest(b"new"))])
        self.assertNotIn("a/Gone.java", found)
        self.assertEqual(seen, {"aidl/I.aidl"})
        self.assertEqual(gecko.source_suffix("java/org/webrtc/X.java"), "org/webrtc/X.java")
        self.assertEqual(gecko.source_suffix("org/mozilla/X.java"), "org/mozilla/X.java")

    def test_root_traversal_and_bounds(self):
        for name in ("other-1.0/x", "firefox-158.0/../x"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                gecko.scan_source(self.tarball([(name, b"x")]), "158.0", {})
        with patch.object(gecko, "SOURCE_MEMBER_LIMIT", 1), self.assertRaisesRegex(ValueError, "Too many"):
            gecko.scan_source(self.tarball([("firefox-158.0/a", b"1"), ("firefox-158.0/b", b"2")]), "158.0", {})
        with patch.object(gecko, "SOURCE_EXPANDED_LIMIT", 3), self.assertRaisesRegex(ValueError, "expands"):
            gecko.scan_source(self.tarball([("firefox-158.0/a", b"12"), ("firefox-158.0/b", b"34")]), "158.0", {})

    def test_links_recorded_inside_root_and_escapes_refused(self):
        def linked(target, kind):
            path = self.work / f"links-{len(list(self.work.iterdir()))}.tar.xz"
            with lzma.open(path, "wb") as stream, tarfile.open(fileobj=stream, mode="w|") as tar:
                member = tarfile.TarInfo("firefox-158.0/dir/link")
                member.type, member.linkname = kind, target
                tar.addfile(member)
            return path
        scan, _, _ = gecko.scan_source(linked("../other", tarfile.SYMTYPE), "158.0", {})
        self.assertEqual(scan["links_not_followed"], 1)
        for target, kind in (("../../outside", tarfile.SYMTYPE), ("/etc/passwd", tarfile.SYMTYPE), ("elsewhere/x", tarfile.LNKTYPE)):
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "escapes"):
                gecko.scan_source(linked(target, kind), "158.0", {})


if __name__ == "__main__":
    unittest.main()
