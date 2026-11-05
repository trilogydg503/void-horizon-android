"""Long-background chain fixture: outlast Android's previous-app window, sample the freezer."""
from patch_support import apply

apply([
    ("tools/fixtures/youtube_chain_fixtures.py", [
        ("const idleGuard=IDLE_GUARD;\n",
         "const idleGuard=IDLE_GUARD,longRun=LONG_FLAG;\n"),
        ("report('ended'+track);let left=10;\n",
         "report('ended'+track);let left=longRun?30:10;\n"),
        ("onclick=()=>{v.currentTime=55;v.play();};\n",
         "onclick=()=>{if(longRun){v.loop=true;v.currentTime=0;\n"
         " setTimeout(()=>{v.loop=false;v.currentTime=v.duration-3;},75000);}else v.currentTime=55;\n"
         " v.play();};\n"),
        ('"IDLE_GUARD", "true" if run.startswith("idle105") else "false")\n',
         '"IDLE_GUARD", "true" if run.startswith("idle105") else "false").replace(\n'
         '        "LONG_FLAG", "true" if run.startswith("long105") else "false")\n'),
    ]),
    ("tools/fixtures/check_background_chain.py", [
        ('    parser.add_argument("--screen-off", action="store_true",',
         '    parser.add_argument("--long", action="store_true", help="Play about 78 s hidden, past the previous-app window; 30-tick countdown; require the service and no freeze")\n'
         '    parser.add_argument("--screen-off", action="store_true",'),
        ('    run = "idle105host" if args.idle_guard else "host105"\n',
         '    run = "long105host" if args.long else "idle105host" if args.idle_guard else "host105"\n'),
        ('    request_log = out / "requests.jsonl"\n',
         '    request_log = out / "requests.jsonl"\n'
         '    sampling = threading.Event()\n'
         '\n'
         '    def sample_freezer():\n'
         '        # Package-limited process state only: oom adj and frozen flag per process.\n'
         '        with (out / "freezer.jsonl").open("w", encoding="utf-8") as log:\n'
         '            while not sampling.wait(2):\n'
         '                text = shell("dumpsys", "activity", "processes", PACKAGE)\n'
         '                procs = {}\n'
         '                for block in text.split("*APP* UID")[1:]:\n'
         '                    name = re.search(r"ProcessRecord\\{\\w+ \\d+:([^/ ]+)/", block)\n'
         '                    adj = re.search(r"\\bcur=(-?\\d+)", block)\n'
         '                    frozen = re.search(r"isFrozen=(\\w+)", block)\n'
         '                    if name:\n'
         '                        short = name.group(1).replace(PACKAGE, "app").replace("_disable_art_image_", "")\n'
         '                        procs[short] = [int(adj.group(1)) if adj else None, frozen.group(1) == "true" if frozen else None]\n'
         '                service = "MediaPlaybackService" in shell("dumpsys", "activity", "services", PACKAGE)\n'
         '                log.write(json.dumps({"t": round(time.time(), 1), "media_service": service, "procs": procs}) + "\\n")\n'
         '                log.flush()\n'
         '\n'),
        ('        shell("input", "keyevent", "3")\n',
         '        shell("input", "keyevent", "3")\n'
         '        if args.long:\n'
         '            threading.Thread(target=sample_freezer, daemon=True).start()\n'),
        ('        time.sleep(30)\n',
         '        time.sleep(150 if args.long else 30)\n'),
        ('        time.sleep(13)\n',
         '        time.sleep(55 if args.long else 13)\n'
         '        sampling.set()\n'),
    ]),
])
