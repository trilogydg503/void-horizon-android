"""BUG-060: candidate preflight accepts only AGP's generated ART baseline-profile pair."""
from patch_support import apply

apply([
    ("tools/release/candidate_preflight.py", [
        ('''from source_bundle import ROOT, cached_file, digest, document, gecko_inputs, json_bytes, publish, require, safe_name, snapshot, validate_inputs
''', '''from source_bundle import ROOT, cached_file, digest, document, gecko_inputs, json_bytes, publish, require, safe_name, snapshot, validate_inputs

# BUG-060: with minified release builds AGP compiles the libraries' baseline profiles
# (Compose ships one) into this exact pair. Generated, so bounded and magic-checked only.
ART_PROFILES = {"assets/dexopt/baseline.prof": b"pro\\0", "assets/dexopt/baseline.profm": b"prm\\0"}
ART_PROFILE_LIMIT = 4 * 1024 * 1024
'''),
        ('''        require({n for n in names if n.startswith("assets/") and not n.endswith("/")} == set(expected),
                "APK asset set differs from reviewed main assets and pinned Gecko omni.ja")
''', '''        packaged = {n for n in names if n.startswith("assets/") and not n.endswith("/")}
        profiles = packaged & set(ART_PROFILES)
        require(profiles in (set(), set(ART_PROFILES)), "Incomplete AGP ART profile pair")
        for name in profiles:
            require(0 < archive.getinfo(name).file_size <= ART_PROFILE_LIMIT and
                    archive.read(name)[:4] == ART_PROFILES[name], "Unexpected ART profile asset: " + name)
        require(packaged - profiles == set(expected),
                "APK asset set differs from reviewed main assets, pinned Gecko omni.ja and AGP ART profiles")
'''),
        ('''    return len(expected)


def r8_records(folder):
''', '''    return len(expected) + len(profiles)


def r8_records(folder):
'''),
        ('''                       "R8 files must be retained from this exact trusted build; hashes alone do not prove build linkage",
''', '''                       "R8 files must be retained from this exact trusted build; hashes alone do not prove build linkage",
                       "AGP ART baseline profiles are generated: only name, pair, size bound and magic are checked",
'''),
    ]),
    ("tools/release/test_release_preparation.py", [
        ('''            with self.assertRaises(ValueError):
                apk_assets(self.archive(**changes), files, b"engine")

    def test_r8_records_require_r8_and_app_mapping(self):
''', '''            with self.assertRaises(ValueError):
                apk_assets(self.archive(**changes), files, b"engine")

    def test_bug060_generated_art_profile_pair_only(self):
        files = {"app/src/main/assets/fixture.txt": b"baseline"}
        pair = {"assets/dexopt/baseline.prof": b"pro\\x00010\\x00x", "assets/dexopt/baseline.profm": b"prm\\x00002\\x00x"}
        self.assertEqual(apk_assets(self.archive(**pair), files, b"engine"), 4)
        for changes in ({"assets/dexopt/baseline.prof": pair["assets/dexopt/baseline.prof"]},
                        {**pair, "assets/dexopt/baseline.prof": b"zip\\x00payload"},
                        {**pair, "assets/dexopt/baseline.profm": b""},
                        {**pair, "assets/dexopt/other.prof": b"pro\\x00010\\x00x"}):
            with self.assertRaises(ValueError):
                apk_assets(self.archive(**changes), files, b"engine")

    def test_r8_records_require_r8_and_app_mapping(self):
'''),
    ]),
])
