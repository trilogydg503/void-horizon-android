"""Watcher: name which of the package's processes are frozen, not just whether any is."""
from patch_support import apply

apply([
    ("tools/fixtures/watch_media_handoff.py", [
        ("            adj = []\n"
         "            frozen = False\n",
         "            frozen = []\n"),
        ("                value = re.search(r\"\\bcur=(-?\\d+)\", block)\n"
         "                if value and \"ProcessRecord\" in block[:120]:\n"
         "                    adj.append(int(value.group(1)))\n"
         "                frozen = frozen or \"isFrozen=true\" in block\n",
         "                name = re.search(r\"ProcessRecord\\{\\w+ \\d+:([^/ ]+)/\", block)\n"
         "                if name and \"isFrozen=true\" in block:\n"
         "                    frozen.append(name.group(1).replace(PACKAGE, \"app\").replace(\"_disable_art_image_\", \"\"))\n"),
        ("                \"frozen\": frozen,\n",
         "                \"frozen\": sorted(frozen),\n"),
    ]),
])
