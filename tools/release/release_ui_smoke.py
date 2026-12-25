"""Smoke the release licences UI and close only the tabs this check owns.

Run after release_acceptance.py, or with --no-fixture-tab. The steps and their safety rules are in
ui_smoke_flow.py. Uses only this app's accessible nodes. No coordinates are guessed.
"""
import argparse
import json
from pathlib import Path
from release_acceptance import ACTIVITY, DEBUG, Device, Failure, RELEASE, require, select_serial
from ui_smoke_flow import UiSmoke

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--adb',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--package',choices=(RELEASE,DEBUG),default=RELEASE,help='The debug app is the owner\'s test app since 2026-11-05')
    parser.add_argument('--no-fixture-tab',action='store_true',help='release_acceptance.py did not just run, so no fixture tab is expected')
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[2]
    require(args.output.resolve().is_relative_to((root/'logs').resolve()) and not args.output.exists(),'New logs output required')
    smoke=UiSmoke(Device(args.adb,select_serial(args.adb,package=args.package)),args.package,ACTIVITY)
    try:
        checks=smoke.run(fixture_tab=not args.no_fixture_tab)
    except Failure as error:
        args.output.write_text(json.dumps({'status':'FAIL','package':args.package,'error':str(error),'own_tab_left_open':smoke.own_tab_open,'original_tab_index':smoke.original},indent=2))
        raise
    args.output.write_text(json.dumps({'status':'PASS','package':args.package,'checks':checks},indent=2))
    print('Release UI smoke PASS')

if __name__=='__main__':main()
