"""Watcher: record each process's oom adj so a restricted tab process shows up."""
from patch_support import apply

apply([
    ("tools/fixtures/watch_media_handoff.py", [
        ("            frozen = []\n",
         "            frozen = []\n"
         "            adj = {}\n"),
        ("                if name and \"isFrozen=true\" in block:\n"
         "                    frozen.append(name.group(1).replace(PACKAGE, \"app\").replace(\"_disable_art_image_\", \"\"))\n",
         "                short = name.group(1).replace(PACKAGE, \"app\").replace(\"_disable_art_image_\", \"\") if name else \"\"\n"
         "                level = re.search(r\"\\bcur=(-?\\d+)\", block)\n"
         "                if name and level:\n"
         "                    adj[short] = int(level.group(1))\n"
         "                if name and \"isFrozen=true\" in block:\n"
         "                    frozen.append(short)\n"),
        ("                \"frozen\": sorted(frozen),\n",
         "                \"adj\": adj,\n"
         "                \"frozen\": sorted(frozen),\n"),
    ]),
])
