"""Release UI smoke: work when the remaining tab is a web page, and leave the owner's tabs as found."""
from patch_support import apply

OLD_MAIN = """def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--adb',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[2]
    require(args.output.resolve().is_relative_to((root/'logs').resolve()) and not args.output.exists(),'New logs output required')
    device=Device(args.adb,select_serial(args.adb))
    require(not media_playing(device,RELEASE),'Release app is playing media')
    device.shell(f'am start -W -n {RELEASE}/{ACTIVITY}')
    def nodes():
        path='/data/local/tmp/vh-release-smoke.xml'
        device.shell(f'uiautomator dump {path}')
        try: tree=ET.fromstring(device.shell(f'cat {path}'))
        finally: device.shell(f'rm {path}')
        return [n for n in tree.iter('node') if n.get('package')==RELEASE]
    def wait(predicate):
        deadline=time.monotonic()+15
        while True:
            matches=[n for n in nodes() if predicate(n)]
            if matches:return matches[0]
            require(time.monotonic()<deadline,'Expected release UI node not found')
    def tap(predicate):
        n=wait(predicate)
        x1,y1,x2,y2=map(int,re.findall(r'\\d+',n.get('bounds','')))
        require(x2>x1 and y2>y1,'Invalid node bounds')
        device.shell(f'input tap {(x1+x2)//2} {(y1+y2)//2}')
    if any(n.get('content-desc')=='Close sheet' for n in nodes()):
        device.shell('input keyevent KEYCODE_BACK')
    tap(lambda n:n.get('content-desc','').startswith('Open tabs:'))
    # Exact fixture title; other tabs are never closed.
    tap(lambda n:n.get('content-desc')=='Close tab: Release fixture ready')
    device.shell('input keyevent KEYCODE_BACK')
    tap(lambda n:n.get('text')=='Licences & notices')
    wait(lambda n:n.get('text')=='Licences and notices')
    tap(lambda n:n.get('text')=='Licence text')
    wait(lambda n:'Mozilla Public License' in n.get('text',''))
    device.shell('input keyevent KEYCODE_BACK')
    device.shell('input keyevent KEYCODE_BACK')
    args.output.write_text(json.dumps({'status':'PASS','checks':['fixture tab closed','offline licences panel','MPL licence text']},indent=2))
    print('Release UI smoke PASS')
"""

NEW_MAIN = """def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--adb',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--package',choices=(RELEASE,DEBUG),default=RELEASE,help='The debug app is the owner\\'s test app since 2026-11-05')
    parser.add_argument('--no-fixture-tab',action='store_true',help='release_acceptance.py did not just run, so no fixture tab is expected')
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[2]
    require(args.output.resolve().is_relative_to((root/'logs').resolve()) and not args.output.exists(),'New logs output required')
    smoke=UiSmoke(Device(args.adb,select_serial(args.adb)),args.package,ACTIVITY)
    try:
        checks=smoke.run(fixture_tab=not args.no_fixture_tab)
    except Failure as error:
        args.output.write_text(json.dumps({'status':'FAIL','package':args.package,'error':str(error),'own_tab_left_open':smoke.own_tab_open,'original_tab_index':smoke.original},indent=2))
        raise
    args.output.write_text(json.dumps({'status':'PASS','package':args.package,'checks':checks},indent=2))
    print('Release UI smoke PASS')
"""

apply([
    ("tools/release/release_ui_smoke.py", [
        ('''"""Smoke the release licences UI and close only the harness-owned fixture tab.

Run after release_acceptance.py on its test profile; never operate on debug data.
Uses only this app's accessible nodes. No coordinates are guessed.
"""
''',
         '''"""Smoke the release licences UI and close only the tabs this check owns.

Run after release_acceptance.py, or with --no-fixture-tab. The steps and their safety rules are in
ui_smoke_flow.py. Uses only this app's accessible nodes. No coordinates are guessed.
"""
'''),
        ("""import json
from pathlib import Path
import re
import time
import xml.etree.ElementTree as ET
from release_acceptance import Device, RELEASE, ACTIVITY, select_serial, media_playing, require
""",
         """import json
from pathlib import Path
from release_acceptance import ACTIVITY, DEBUG, Device, Failure, RELEASE, require, select_serial
from ui_smoke_flow import UiSmoke
"""),
        (OLD_MAIN, NEW_MAIN),
    ]),
])
