"""BUG-069: safety guards were `assert`s (removed by `python -O`); signing keys not git-ignored."""
from patch_support import apply

REQUIRE = '''def require(condition, message):
    """Explicit check: unlike assert, it also runs under `python -O`."""
    if not condition:
        raise SystemExit("REFUSED: " + message)


'''

apply([
    ("tools/release/sign_personal_apk.py", [
        ('''def main():
''', REQUIRE + '''def main():
'''),
        ("    assert not folder.is_relative_to(root), 'Signing key must be outside the repository'\n",
         "    require(not folder.is_relative_to(root), 'Signing key must be outside the repository')\n"),
        ("    assert args.input.is_file() and not args.output.exists()\n",
         "    require(args.input.is_file() and not args.output.exists(), 'Input APK must exist and the output must be new')\n"),
        ("    assert key.exists() == credentials.exists(), 'Incomplete key setup; inspect before retrying'\n",
         "    require(key.exists() == credentials.exists(), 'Incomplete key setup; inspect before retrying')\n"),
    ]),
    ("tools/release/run_phone_suite.py", [
        ('''def main():
''', REQUIRE + '''def main():
'''),
        ("    assert out.is_relative_to((ROOT / 'logs').resolve()) and not out.exists()\n",
         "    require(out.is_relative_to((ROOT / 'logs').resolve()) and not out.exists(), 'Output must be a new folder under logs')\n"),
        ("    assert len(devices) == 1, 'Exactly one authorized phone required'\n",
         "    require(len(devices) == 1, 'Exactly one authorized phone required')\n"),
        ("                assert sock.connect_ex(('127.0.0.1',port)) != 0, f'Port busy: {port}'\n",
         "                require(sock.connect_ex(('127.0.0.1',port)) != 0, f'Port busy: {port}')\n"),
        ("            assert f'tcp:{port} ' not in adb('reverse','--list')\n",
         "            require(f'tcp:{port} ' not in adb('reverse','--list'), f'Existing reverse mapping on {port}; preserving it')\n"),
        ("        assert all(p.poll() is None for p in processes), 'Fixture exited'\n",
         "        require(all(p.poll() is None for p in processes), 'Fixture exited')\n"),
        ("            assert re.fullmatch(r'com\\.voidhorizon\\.browser\\.[A-Za-z0-9_]+(?:#[A-Za-z0-9_]+)?',args.class_name)\n",
         "            require(re.fullmatch(r'com\\.voidhorizon\\.browser\\.[A-Za-z0-9_]+(?:#[A-Za-z0-9_]+)?',args.class_name), 'Unreviewed test class name')\n"),
        ("        assert result.returncode == 0 and all(v==0 for v in report['audits'].values()), 'Suite/audit failed'\n",
         "        require(result.returncode == 0 and all(v==0 for v in report['audits'].values()), 'Suite/audit failed')\n"),
        ("""'--restart-verify'],stdout=log,stderr=subprocess.STDOUT).returncode
            report['restart'] = code
            assert code == 0, 'HTTP restart audit failed'
        if not args.class_name:""",
         """'--restart-verify'],stdout=log,stderr=subprocess.STDOUT).returncode
            report['restart'] = code
            require(code == 0, 'HTTP restart audit failed')
        if not args.class_name:"""),
        ("            assert re.search(r'^'+re.escape(devices[0])+r'\\s+device\\b',rows,re.M)\n",
         "            require(re.search(r'^'+re.escape(devices[0])+r'\\s+device\\b',rows,re.M), 'Selected phone unavailable before restart batch')\n"),
        ("            assert code == 0, 'HTTP restart batch failed'\n",
         "            require(code == 0, 'HTTP restart batch failed')\n"),
        ("""str(restart_since),'--restart-verify'],stdout=log,stderr=subprocess.STDOUT).returncode
            report['restart'] = code
            assert code == 0, 'HTTP restart audit failed'""",
         """str(restart_since),'--restart-verify'],stdout=log,stderr=subprocess.STDOUT).returncode
            report['restart'] = code
            require(code == 0, 'HTTP restart audit failed')"""),
        ("        assert before == after, 'Protected owner files changed'\n",
         "        require(before == after, 'Protected owner files changed')\n"),
    ]),
    ("tools/release/inspect_gecko_update.py", [
        ("    assert len(data) <= 1024 * 1024\n",
         "    if len(data) > 1024 * 1024:\n        raise SystemExit('POM exceeds bound')\n"),
    ]),
    (".gitignore", [
        ('''*.jks
*.keystore
''', '''*.jks
*.keystore
# BUG-069: PKCS#12 keys (the personal signing helper's format)
*.p12
*.pfx
'''),
    ]),
])
