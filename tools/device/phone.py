"""Pick the phone a tool talks to, by model name, when several are plugged in (BUG-122).

Test packages (debug, canary, engine spikes) only ever go to the test phone, TEST_PHONE below,
even when ANDROID_SERIAL names another one. The daily app lives on every phone, so its tools
use ANDROID_SERIAL, or the only phone connected, and otherwise refuse and ask.

    python tools\\device\\phone.py --list
    $env:ANDROID_SERIAL = python tools\\device\\phone.py --phone "Pixel 10"
    $env:ANDROID_SERIAL = python tools\\device\\phone.py --test

Prints the serial for a command to use; messages name models only, so they are safe to quote.
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

TEST_PHONE = "Pixel 9a"  # holds the debug and canary apps; change it here if the test phone changes
DAILY_PACKAGE = "com.voidhorizon.browser"


class PhoneError(Exception):
    pass


def default_adb():
    found = shutil.which("adb")
    return Path(found) if found else Path(os.environ.get("LOCALAPPDATA", "")) / "Android/Sdk/platform-tools/adb.exe"


def parse(listing):
    """`adb devices -l` rows as (serial, state, model); the state is the second field."""
    phones = []
    for line in listing.splitlines():
        fields = line.split()
        if len(fields) < 2 or line.startswith(("List of devices", "*")):
            continue
        model = next((f[len("model:"):].replace("_", " ") for f in fields[2:] if f.startswith("model:")), "unknown model")
        phones.append((fields[0], fields[1], model))
    return phones


def choose(listing, package=DAILY_PACKAGE, serial=None, phone=None):
    """The serial to use, or PhoneError. `serial` is ANDROID_SERIAL; `phone` a model name."""
    phones = parse(listing)
    ready = [p for p in phones if p[1] == "device"]
    seen = ", ".join(f"{model} ({state})" for _, state, model in phones) or "none"
    if package != DAILY_PACKAGE:
        if phone and phone.casefold() != TEST_PHONE.casefold():
            raise PhoneError(f"{package} is a test package and only runs on the {TEST_PHONE}, not on the {phone}")
        phone = TEST_PHONE
    if serial:
        match = next((p for p in ready if p[0] == serial), None)
        if match is None:
            raise PhoneError(f"ANDROID_SERIAL is not an authorized, online device. Connected: {seen}")
        if phone and match[2].casefold() != phone.casefold():
            raise PhoneError(f"ANDROID_SERIAL selects the {match[2]}, but this needs the {phone}. "
                             "Clear it with: Remove-Item Env:ANDROID_SERIAL")
        return serial
    if phone:
        ready = [p for p in ready if p[2].casefold() == phone.casefold()]
        if len(ready) != 1:
            raise PhoneError(f"Exactly one authorized {phone} required ({len(ready)} ready). Connected: {seen}. "
                             "Plug it in, unlock it and accept USB debugging")
    elif len(ready) != 1:
        raise PhoneError(f"Exactly one authorized device required ({len(ready)} ready). Connected: {seen}. With several, "
                         "choose one: $env:ANDROID_SERIAL = python tools\\device\\phone.py --phone \"<model>\"")
    return ready[0][0]


def select(package=DAILY_PACKAGE, phone=None, adb=None):
    listing = subprocess.check_output([str(adb or default_adb()), "devices", "-l"], text=True, timeout=60)
    return choose(listing, package, os.environ.get("ANDROID_SERIAL"), phone)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--list", action="store_true", help="Connected models and states, no serials")
    target.add_argument("--phone", help='Model name, for example "Pixel 10"')
    target.add_argument("--test", action="store_true", help=f"The test phone ({TEST_PHONE})")
    target.add_argument("--package", help="The phone for this package's tools")
    args = parser.parse_args(argv)
    try:
        listing = subprocess.check_output([str(default_adb()), "devices", "-l"], text=True, timeout=60)
        if args.list:
            for _, state, model in parse(listing):
                print(f"{model}: {state}{' (test phone)' if model.casefold() == TEST_PHONE.casefold() else ''}")
        elif args.package:
            print(choose(listing, args.package, os.environ.get("ANDROID_SERIAL")))
        else:
            # An explicit model replaces whatever ANDROID_SERIAL held before.
            print(choose(listing, phone=TEST_PHONE if args.test else args.phone))
    except (PhoneError, OSError, subprocess.SubprocessError) as error:
        print(f"REFUSED: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
