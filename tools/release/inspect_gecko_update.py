"""Read-only bounded metadata comparison for the October security update."""
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = 'https://maven.mozilla.org/maven2/org/mozilla/geckoview/geckoview-arm64-v8a/'
NS = {'m': 'http://maven.apache.org/POM/4.0.0'}
for version in ('158.0.20261007201254', '158.0.20261021001945'):
    with urllib.request.urlopen(BASE + version + '/geckoview-arm64-v8a-' + version + '.pom', timeout=30) as response:
        data = response.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise SystemExit('POM exceeds bound')
    root = ET.fromstring(data)
    print(version, root.findtext('m:scm/m:tag', namespaces=NS))
    print([(d.findtext('m:groupId', namespaces=NS), d.findtext('m:artifactId', namespaces=NS), d.findtext('m:version', namespaces=NS)) for d in root.findall('m:dependencies/m:dependency', NS)])
    Path('logs/gecko-' + version + '.pom').write_bytes(data)
