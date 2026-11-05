"""Heavy-page chain fixture for hidden timer throttling."""
from patch_support import apply

apply([
    ("tools/fixtures/youtube_chain_fixtures.py", [
        ("const idleGuard=IDLE_GUARD,longRun=LONG_FLAG;\n",
         "const idleGuard=IDLE_GUARD,longRun=LONG_FLAG,heavy=HEAVY_FLAG;\n"),
        ("report('ended'+track);let left=longRun?30:10;\n",
         "report('ended'+track);let left=longRun&&!heavy?30:10;\n"
         " if(heavy)setInterval(()=>{const s=performance.now();while(performance.now()-s<300);},500);\n"),
        ('        "LONG_FLAG", "true" if run.startswith("long105") else "false")\n',
         '        "LONG_FLAG", "true" if run.startswith("long105") else "false").replace(\n'
         '        "HEAVY_FLAG", "true" if "heavy" in run else "false")\n'),
    ]),
    ("tools/fixtures/check_background_chain.py", [
        ('    parser.add_argument("--screen-off", action="store_true",',
         '    parser.add_argument("--heavy", action="store_true", help="With --long: page burns CPU on timers between tracks; require ticks near 1 s apart")\n'
         '    parser.add_argument("--screen-off", action="store_true",'),
        ('    args = parser.parse_args()\n',
         '    args = parser.parse_args()\n'
         '    args.long = args.long or args.heavy\n'),
        ('    run = "long105host" if args.long else',
         '    run = "long105heavy" if args.heavy else "long105host" if args.long else'),
        ('        print(json.dumps(report), flush=True)\n',
         '        if args.heavy:\n'
         '            events = [(row["t"], row["path"].rsplit("&ev=", 1)[1]) for row in rows if "/ok/chain-report" in row["path"] and "&ev=" in row["path"]]\n'
         '            done = next((t for t, event in events if event == "playing2"), None)\n'
         '            ticks = [t for t, event in events if event.startswith("tick") and ended is not None and t >= ended and (done is None or t <= done)]\n'
         '            report["ticks"] = len(ticks)\n'
         '            report["tick_gap_max"] = round(max((b - a for a, b in zip(ticks, ticks[1:])), default=0), 1)\n'
         '            report["next_after_end"] = round(done - ended, 1) if done and ended else None\n'
         '            report["long_ok"] = report["long_ok"] and bool(done) and report["tick_gap_max"] <= 3\n'
         '        print(json.dumps(report), flush=True)\n'),
    ]),
])
