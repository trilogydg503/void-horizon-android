"""Validate and retain current-batch instrumentation XML (BUG-072)."""
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET


def result_snapshot(folder):
    return {path.name: (path.stat().st_mtime_ns, hashlib.sha256(path.read_bytes()).hexdigest())
            for path in Path(folder).glob("TEST-*.xml")}


def capture_results(folder, output, previous, selected=None):
    """Require fresh reports, reconcile counters, and aggregate every result file.

    Preserve XML before validation, including failed/stale evidence. Never delete previous
    build reports to make a run appear fresh. Output is an existing run-owned directory.
    """
    files = sorted(Path(folder).glob("TEST-*.xml"))
    if not files:
        raise SystemExit("REFUSED: missing instrumentation XML result evidence")
    totals = dict(tests=0, failures=0, errors=0, skipped=0, suites=0)
    identities = set()
    current = result_snapshot(folder)
    for path in files:
        body = path.read_bytes()
        (Path(output) / path.name).write_bytes(body)
        if previous.get(path.name) == current[path.name]:
            raise SystemExit("REFUSED: stale instrumentation XML result evidence")
        try:
            root = ET.fromstring(body)
            if root.tag == "testsuite":
                suites = [root]
            elif root.tag == "testsuites" and len(root) and all(child.tag == "testsuite" for child in root):
                suites = list(root)
            else:
                raise ValueError("expected testsuite or nonempty testsuites")
            counts = dict(tests=0, failures=0, errors=0, skipped=0)
            cases = []
            for element in suites:
                children = element.findall("testcase")
                declared = {name: int(element.get(name, "0")) for name in counts}
                observed = dict(tests=len(children), failures=sum(case.find("failure") is not None for case in children),
                                errors=sum(case.find("error") is not None for case in children),
                                skipped=sum(case.find("skipped") is not None for case in children))
                if declared != observed:
                    raise ValueError("suite counters do not match testcases")
                cases.extend(children)
                for name, count in declared.items():
                    counts[name] += count
            if root.tag == "testsuites" and {name: int(root.get(name, "0")) for name in counts} != counts:
                raise ValueError("aggregate counters do not match suites")
            totals["suites"] += len(suites)
            for case in cases:
                identity = (case.get("classname"), case.get("name"))
                if not all(identity) or identity in identities:
                    raise ValueError("missing or duplicate testcase identity")
                identities.add(identity)
                if selected:
                    class_name, _, method = selected.partition("#")
                    if identity[0] != class_name or (method and identity[1] != method):
                        raise ValueError("testcase does not match selected class/method")
            for name, count in counts.items():
                totals[name] += count
        except (ET.ParseError, ValueError) as error:
            raise SystemExit(f"REFUSED: invalid instrumentation XML result evidence ({error})") from error
    if totals["tests"] <= totals["skipped"] or totals["failures"] or totals["errors"]:
        raise SystemExit("REFUSED: instrumentation XML results contain failures/errors or no executed tests")
    return totals
