"""Slice 4 audit: two protected loads, one deliberate playback, fresh form on reopen."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def audit(shield, context):
    shield=[r for r in shield if
            parse_qs(urlsplit(r['path']).query).get('run')==['reopen-shield']]
    paths=[urlsplit(r['path']).path for r in shield]
    ok=(paths.count('/cold.html')==2 and sum(x.startswith('/ok/') for x in paths)>=2 and
        not any(x.startswith(('/ads/','/track/')) for x in paths))
    results=[('reopen-shield',ok,f'documents={paths.count("/cold.html")}')]
    rows=[r for r in context if r.get('run')=='reopen-media']
    values=[r['value'] for r in rows if r.get('case')=='reopen']
    results.append(('reopen-media',values==['blocked initial','playing changed','blocked initial'],str(values)))
    return results


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--since-file',required=True,type=Path)
    args=p.parse_args()
    since=datetime.fromisoformat(args.since_file.read_text(encoding='utf-8-sig').strip()).timestamp()
    def read(path):
        return [r for s in Path(path).read_text(encoding='utf-8').splitlines() if s.strip()
                and (r:=json.loads(s)).get('t',0)>=since]
    results=audit(read('logs/fixtures/requests.jsonl'),read('logs/fixtures/context.jsonl'))
    for name,passed,detail in results:
        print(f'{"PASS" if passed else "FAIL"} {name}: {detail}')
    raise SystemExit(0 if all(ok for _,ok,_ in results) else 1)


if __name__=='__main__':
    main()
