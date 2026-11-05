"""Watcher: stream the kept log lines, because the phone's log buffer overflows within minutes."""
from patch_support import apply

apply([
    ("tools/fixtures/watch_media_handoff.py", [
        ("Sends no input, starts nothing and never sleeps, wakes or unlocks the phone. Samples only\n"
         "this package's process state, its media session state and its own VHMedia log tag, so no\n"
         "titles, URLs or other apps' details are recorded. Prints one line per change.\n",
         "Sends no input, starts nothing and never sleeps, wakes or unlocks the phone. Samples only\n"
         "this package's process state and media session state, and streams only VHMedia and VHT log\n"
         "lines, so no titles, URLs or other apps' details are kept. Streaming matters: the phone's\n"
         "log buffer overflows within minutes. Prints one line per change.\n"),
        ("import subprocess\n"
         "import time\n",
         "import subprocess\n"
         "import threading\n"
         "import time\n"),
        ("    last = None\n",
         "    last = None\n"
         "    stream = subprocess.Popen([str(ADB), \"logcat\", \"-T\", since, \"-v\", \"time\"],\n"
         "                              stdout=subprocess.PIPE, text=True, errors=\"replace\")\n"
         "\n"
         "    def keep_lines():\n"
         "        with (out / \"vhmedia.txt\").open(\"w\", encoding=\"utf-8\") as kept:\n"
         "            for line in stream.stdout:\n"
         "                if \"VHT \" in line or \"VHMedia\" in line:\n"
         "                    kept.write(line)\n"
         "                    kept.flush()\n"
         "\n"
         "    threading.Thread(target=keep_lines, daemon=True).start()\n"),
        ("    tagged = subprocess.run([str(ADB), \"logcat\", \"-d\", \"-T\", since, \"-s\", \"VHMedia:*\"],\n"
         "                            capture_output=True, text=True, errors=\"replace\").stdout\n"
         "    (out / \"vhmedia.txt\").write_text(tagged, encoding=\"utf-8\")\n"
         "    print(tagged, flush=True)\n",
         "    stream.terminate()\n"),
    ]),
])
