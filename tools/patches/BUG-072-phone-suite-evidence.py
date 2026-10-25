"""Require current, complete phone-suite XML for both instrumentation batches."""
from patch_support import apply

apply([
    ("tools/release/run_phone_suite.py", [
        ('''import xml.etree.ElementTree as ET
''', '''from phone_results import result_snapshot, capture_results
'''),
        ('''    report = {'tests': None, 'audits': {}}
''', '''    report = {'tests': None, 'audits': {}, 'status': 'FAIL'}
    results_dir = ROOT/'app/build/outputs/androidTest-results/connected/debug'
'''),
        ('''        with (out/'gradle.txt').open('wb') as log:
            result = subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        for file in (ROOT/'app/build/outputs/androidTest-results/connected/debug').glob('TEST-*.xml'):
            (out/file.name).write_bytes(file.read_bytes())
            report['tests'] = ET.parse(file).getroot().attrib
''', '''        previous_results = result_snapshot(results_dir)
        with (out/'gradle.txt').open('wb') as log:
            result = subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        report['tests'] = capture_results(results_dir, out, previous_results, args.class_name)
'''),
        ('''            with (out/'restart-gradle.txt').open('wb') as log:
                code = subprocess.run(restart,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT).returncode
            require(code == 0, 'HTTP restart batch failed')
''', '''            previous_results = result_snapshot(results_dir)
            with (out/'restart-gradle.txt').open('wb') as log:
                code = subprocess.run(restart,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT).returncode
            restart_output = out/'restart-results'
            restart_output.mkdir()
            report['restart_tests'] = capture_results(results_dir, restart_output, previous_results,
                                                     'com.voidhorizon.browser.HttpExceptionTest#restartScope')
            require(code == 0, 'HTTP restart batch failed')
'''),
        ('''            require(code == 0, 'HTTP restart audit failed')
    finally:
''', '''            require(code == 0, 'HTTP restart audit failed')
        report['status'] = 'PASS'
    except (Exception, SystemExit) as error:
        report['failure'] = str(error)
        raise
    finally:
'''),
        ('''        report['profile_unchanged'] = before == after
''', '''        report['profile_unchanged'] = before == after
        if before != after:
            report['status'] = 'FAIL'
'''),
    ]),
])
