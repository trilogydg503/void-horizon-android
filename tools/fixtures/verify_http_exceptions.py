"""Audit HttpExceptionTest from HTTP-only server and existing Shield server logs."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since-file", type=Path, required=True)
    parser.add_argument("--restart-verify", action="store_true")
    args = parser.parse_args()
    since = datetime.fromisoformat(args.since_file.read_text(encoding="utf-8-sig").strip()).timestamp()

    def read(name):
        path = Path("logs/fixtures") / name
        return [row for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()
                if (row := json.loads(line))["t"] >= since]

    http = read("http-exceptions.jsonl")
    shield = read("requests.jsonl")
    failed = False

    def check(ok, message):
        nonlocal failed
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} {message}")

    def run_of(row):
        return parse_qs(urlsplit(row["path"]).query).get("run", [""])[0]

    roots = [row for row in http if urlsplit(row["path"]).path == "/"]
    check(not roots, f"anonymous root HTTP probes={len(roots)} (want 0)")
    if args.restart_verify:
        allowed = {}
        never = ["httprestartverify"]
    else:
        allowed = {"httpnormal": 2, "httpsame": 1, "httprestartprepare": 1}
        never = ["httpother", "httpport", "httpprivate", "httpprivatefresh", "httpstale", "httpstaleagain", "httpcert"]
    for run, count in allowed.items():
        documents = [r for r in http if run_of(r) == run and urlsplit(r["path"]).path == "/page"]
        controls = [r for r in http if run_of(r) == run and urlsplit(r["path"]).path == "/control/check"]
        if run != "httpsame":
            check(len(controls) == 1 and all(r["t"] > controls[0]["t"] for r in documents), f"{run}: HTTP document follows explicit-consent checkpoint")
        arrivals = [urlsplit(r["path"]).path for r in shield if run_of(r) == run]
        leaks = [p for p in arrivals if p.startswith(("/ads/", "/track/"))]
        ok = [p for p in arrivals if p.startswith("/ok/")]
        check(len(documents) == count and not leaks and len(ok) == count,
              f"{run}: documents={len(documents)}/{count} allowed={len(ok)}/{count} leaks={len(leaks)}")
    for run in never:
        docs = [r for r in http if run_of(r) == run and urlsplit(r["path"]).path != "/control/check"]
        controls = [r for r in http if run_of(r) == run and urlsplit(r["path"]).path == "/control/check"]
        check(not docs and len(controls) == 1, f"{run}: unapproved documents={len(docs)}, checkpoint={len(controls)}")
    if not args.restart_verify:
        redirects = [r for r in http if run_of(r) == 'httpredirect' and urlsplit(r['path']).path == '/redirect']
        followed = [r for r in http if run_of(r) == 'httpredirect' and urlsplit(r['path']).path == '/page']
        check(len(redirects) == 1 and not followed, 'cross-origin redirect does not inherit HTTP consent')
        for run in ("httpprivateframe", "httpprivateimage", "httpprivatescript", "httpprivatefetch", "httpprivatews"):
            hits = [r for r in http if run_of(r) == run]
            check(not hits, f"{run}: private unencrypted arrivals={len(hits)}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
