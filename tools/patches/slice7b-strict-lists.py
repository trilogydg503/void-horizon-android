"""Slice 7b (owner approval 2026-10-29): fetch/pin Fanboy's Annoyance List for Strict.

update-lists.ps1 learns the third list (tagged mode "strict" in SOURCES.json) and an -Only
switch, so adding it does not also refresh the EasyList/EasyPrivacy baseline. The debug list
fixture server may serve the file for Strict update tests.
"""
from patch_support import apply

apply([
    ("tools/shield/update-lists.ps1", [
        ('''  Refreshes the bundled EasyList / EasyPrivacy files and their provenance (SOURCES.json).
''', '''  Refreshes the bundled EasyList / EasyPrivacy / Fanboy's Annoyance (Strict only) files and
  their provenance (SOURCES.json).
'''),
        ('''.EXAMPLE
  .\\tools\\shield\\update-lists.ps1
#>
''', '''.PARAMETER Only
  Refresh only these files; every other entry in SOURCES.json is kept unchanged.

.EXAMPLE
  .\\tools\\shield\\update-lists.ps1
.EXAMPLE
  .\\tools\\shield\\update-lists.ps1 -Only fanboy-annoyance.txt
#>
param([string[]]$Only)
'''),
        ('''    @{ file = "easyprivacy.txt"; url = "https://easylist.to/easylist/easyprivacy.txt" }
)
''', '''    @{ file = "easyprivacy.txt"; url = "https://easylist.to/easylist/easyprivacy.txt" },
    # Owner approval 2026-10-29: Strict mode only (docs/SHIELD-STRICT.md).
    @{ file = "fanboy-annoyance.txt"; url = "https://easylist.to/easylist/fanboy-annoyance.txt"; mode = "strict" }
)
'''),
        ('''foreach ($l in $lists) {
    $target = Join-Path $dir $l.file
''', '''foreach ($l in $lists) {
    if ($Only -and $Only -notcontains $l.file) {
        if ($old[$l.file]) { $entries += $old[$l.file] }
        continue
    }
    $target = Join-Path $dir $l.file
'''),
        ('''    $entries += [ordered]@{
        file = $l.file
''', '''    $entry = [ordered]@{
        file = $l.file
'''),
        ('''        attribution = "The EasyList authors (https://easylist.to/)"
    }
}
''', '''        attribution = "The EasyList authors (https://easylist.to/)"
    }
    if ($l.mode) { $entry.mode = $l.mode }
    $entries += $entry
}
'''),
    ]),
    ("tools/fixtures/list_update_server.py", [
        ('''FILES = {"easylist.txt", "easyprivacy.txt"}
''', '''FILES = {"easylist.txt", "easyprivacy.txt", "fanboy-annoyance.txt"}  # the last: Strict updates
'''),
        ('''        m = re.fullmatch(r"/lists/([a-z0-9-]{1,48})/([a-z]+\\.txt)", parts.path)
''', '''        m = re.fullmatch(r"/lists/([a-z0-9-]{1,48})/([a-z-]{1,40}\\.txt)", parts.path)
'''),
    ]),
])
