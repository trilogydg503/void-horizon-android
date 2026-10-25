"""Finish BUG-072 against AGP's live aggregate XML; validate parent and child counts."""
from patch_support import apply

apply([("tools/release/phone_results.py", [
    ('''    totals = dict(tests=0, failures=0, errors=0, skipped=0, suites=len(files))
''', '''    totals = dict(tests=0, failures=0, errors=0, skipped=0, suites=0)
'''),
    ('''            if root.tag != "testsuite":
                raise ValueError("expected testsuite")
            cases = root.findall("testcase")
            counts = {name: int(root.get(name, "0")) for name in totals if name != "suites"}
            observed = dict(tests=len(cases), failures=sum(case.find("failure") is not None for case in cases),
                            errors=sum(case.find("error") is not None for case in cases),
                            skipped=sum(case.find("skipped") is not None for case in cases))
            if counts != observed or any(count < 0 for count in counts.values()):
                raise ValueError("counters do not match testcases")
''', '''            if root.tag == "testsuite":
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
'''),
])])
