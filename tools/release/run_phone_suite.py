"""Run all debug phone tests and server audits while preserving owner files."""
import argparse
import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from phone_results import result_snapshot, capture_results

ROOT = Path(__file__).resolve().parents[2]
ADB = Path(r'C:\Users\Owner\AppData\Local\Android\Sdk\platform-tools\adb.exe')
FILES = ('session.json', 'bookmarks.json', 'downloads.json', 'history.json')
PORTS = (*range(8711, 8719), 8720, 8723, 8724)
AUDITS = ('permission_startup','shield_panel','scriptlets','tabs','downloads','session_restore','youtube_controls','private_tabs','filter_updates','capture_permissions','location_permissions','incoming_links','download_manager','accessibility','http_exceptions','frame_probe','page_prompts','link_menu','page_share','reopen_tabs','list_selection','address_suggestions','bookmark_import','third_party_cookies','request_inspector','image_actions','youtube_video_ads','save_as','pdf_viewer','page_display')

def require(condition, message):
    """Explicit check: unlike assert, it also runs under `python -O`."""
    if not condition:
        raise SystemExit("REFUSED: " + message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--class-name', help='One focused instrumentation class; skips unrelated audits')
    parser.add_argument('--restart-only', action='store_true', help='Verify HTTP exception expiry after a previous full run')
    args = parser.parse_args()
    if args.restart_only:
        args.class_name = 'com.voidhorizon.browser.HttpExceptionTest#restartScope'
    out = args.output.resolve()
    require(out.is_relative_to((ROOT / 'logs').resolve()) and not out.exists(), 'Output must be a new folder under logs')
    out.mkdir(parents=True)
    rows = subprocess.check_output([str(ADB), 'devices', '-l'], text=True)
    devices = re.findall(r'^(\S+)\s+device\b', rows, re.M)
    require(len(devices) == 1, 'Exactly one authorized phone required')
    env = dict(os.environ, ANDROID_SERIAL=devices[0], JAVA_HOME=r'C:\Program Files\Android\Android Studio\jbr', TEMP=str(ROOT/'logs/java-tmp'), TMP=str(ROOT/'logs/java-tmp'), JDK_JAVA_OPTIONS='-Djava.io.tmpdir="'+str(ROOT/'logs/java-tmp')+'"')
    def adb(*cmd):
        return subprocess.check_output([str(ADB), '-s', devices[0], *cmd], text=True)
    def hashes():
        return {f: adb('shell','run-as','com.voidhorizon.browser.debug','sha256sum','files/profile/'+f).split()[0] for f in FILES}
    before = hashes()
    (out/'before.json').write_text(json.dumps(before))
    processes, handles, mapped = [], [], []
    report = {'tests': None, 'audits': {}, 'status': 'FAIL'}
    results_dir = ROOT/'app/build/outputs/androidTest-results/connected/debug'
    try:
        import socket
        for port in (*PORTS, 8719):
            with socket.socket() as sock:
                require(sock.connect_ex(('127.0.0.1',port)) != 0, f'Port busy: {port}')
            require(f'tcp:{port} ' not in adb('reverse','--list'), f'Existing reverse mapping on {port}; preserving it')
        for script in ('shield_fixture_server','shield_panel_server','list_update_server','capture_permission_server','http_exception_server','landscape_server','prompt_server','context_server'):
            handle = (out/(script+'.txt')).open('wb'); handles.append(handle)
            cmd = [sys.executable,str(ROOT/'tools/fixtures'/ (script+'.py'))]
            if script == 'http_exception_server':
                cmd += ['--cert','logs/http-fixture-cert.pem','--key','logs/http-fixture-key.pem']
            processes.append(subprocess.Popen(cmd,cwd=ROOT,stdout=handle,stderr=subprocess.STDOUT))
        time.sleep(3)
        require(all(p.poll() is None for p in processes), 'Fixture exited')
        for port in PORTS:
            adb('reverse',f'tcp:{port}',f'tcp:{port}'); mapped.append(port)
        since = out/'start.txt'
        since.write_text(datetime.datetime.now(datetime.timezone.utc).isoformat())
        cmd = [str(ROOT/'gradlew.bat'),'--no-daemon',':app:connectedDebugAndroidTest','-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true','-Pandroid.testInstrumentationRunnerArguments.vhHttpFixtures=true','-Pandroid.testInstrumentationRunnerArguments.vhRealSites=true']
        if args.class_name:
            require(re.fullmatch(r'com\.voidhorizon\.browser\.[A-Za-z0-9_]+(?:#[A-Za-z0-9_]+)?',args.class_name), 'Unreviewed test class name')
            cmd.append('-Pandroid.testInstrumentationRunnerArguments.class='+args.class_name)
        if args.restart_only:
            cmd.append('-Pandroid.testInstrumentationRunnerArguments.vhHttpRestartStage=verify')
        previous_results = result_snapshot(results_dir)
        with (out/'gradle.txt').open('wb') as log:
            result = subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        report['tests'] = capture_results(results_dir, out, previous_results, args.class_name)
        print('Suite', report['tests'], flush=True)
        for audit in (() if args.class_name else AUDITS):
            with (out/(audit+'.txt')).open('wb') as log:
                code = subprocess.run([sys.executable,str(ROOT/'tools/fixtures'/('verify_'+audit+'.py')),'--since-file',str(since)],stdout=log,stderr=subprocess.STDOUT).returncode
            report['audits'][audit] = code
            print(audit,code,flush=True)
        require(result.returncode == 0 and all(v==0 for v in report['audits'].values()), 'Suite/audit failed')
        if args.restart_only:
            with (out/'restart-audit.txt').open('wb') as log:
                code = subprocess.run([sys.executable,str(ROOT/'tools/fixtures/verify_http_exceptions.py'),'--since-file',str(since),'--restart-verify'],stdout=log,stderr=subprocess.STDOUT).returncode
            report['restart'] = code
            require(code == 0, 'HTTP restart audit failed')
        if not args.class_name:
            rows = subprocess.check_output([str(ADB),'devices','-l'],text=True)
            require(re.search(r'^'+re.escape(devices[0])+r'\s+device\b',rows,re.M), 'Selected phone unavailable before restart batch')
            restart_since = out/'restart-start.txt'
            restart_since.write_text(datetime.datetime.now(datetime.timezone.utc).isoformat())
            restart = cmd + ['-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.HttpExceptionTest#restartScope','-Pandroid.testInstrumentationRunnerArguments.vhHttpRestartStage=verify']
            previous_results = result_snapshot(results_dir)
            with (out/'restart-gradle.txt').open('wb') as log:
                code = subprocess.run(restart,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT).returncode
            restart_output = out/'restart-results'
            restart_output.mkdir()
            report['restart_tests'] = capture_results(results_dir, restart_output, previous_results,
                                                     'com.voidhorizon.browser.HttpExceptionTest#restartScope')
            require(code == 0, 'HTTP restart batch failed')
            with (out/'restart-audit.txt').open('wb') as log:
                code = subprocess.run([sys.executable,str(ROOT/'tools/fixtures/verify_http_exceptions.py'),'--since-file',str(restart_since),'--restart-verify'],stdout=log,stderr=subprocess.STDOUT).returncode
            report['restart'] = code
            require(code == 0, 'HTTP restart audit failed')
        report['status'] = 'PASS'
    except (Exception, SystemExit) as error:
        report['failure'] = str(error)
        raise
    finally:
        for port in mapped: adb('reverse','--remove',f'tcp:{port}')
        for process in processes:
            if process.poll() is None: process.terminate(); process.wait(timeout=15)
        for handle in handles: handle.close()
        after = hashes()
        report['profile_unchanged'] = before == after
        if before != after:
            report['status'] = 'FAIL'
        (out/'after.json').write_text(json.dumps(after))
        (out/'summary.json').write_text(json.dumps(report,indent=2))
        print('Profile unchanged:',before == after,flush=True)
        require(before == after, 'Protected owner files changed')

if __name__ == '__main__':
    main()
