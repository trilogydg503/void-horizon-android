"""BUG-122: phone selection with several phones connected. Fake listings only, never a phone."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/device"))
import phone  # noqa: E402

HEAD = "List of devices attached\n"
NINE = "SERIAL9 device product:tegu_beta model:Pixel_9a device:tegu transport_id:13\n"
TEN = "SERIAL10 device product:frankel_beta model:Pixel_10 device:frankel transport_id:14\n"
DEBUG = "com.voidhorizon.browser.debug"
CANARY = "com.voidhorizon.browser.canary"


class PhoneSelectionTest(unittest.TestCase):
    def test_test_packages_pick_the_test_phone_among_several(self):
        for package in (DEBUG, CANARY, "com.voidhorizon.spike.gecko"):
            for listing in (NINE + TEN, TEN + NINE, NINE):
                with self.subTest(package=package, listing=listing):
                    self.assertEqual(phone.choose(HEAD + listing, package), "SERIAL9")

    def test_test_packages_never_reach_another_phone(self):
        cases = ((TEN, None, "Pixel 9a required"), (NINE + TEN, "SERIAL10", "selects the Pixel 10"),
                 (TEN + NINE.replace(" device ", " unauthorized "), None, "unauthorized"))
        for listing, serial, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(phone.PhoneError, message):
                phone.choose(HEAD + listing, DEBUG, serial)
        with self.assertRaisesRegex(phone.PhoneError, "only runs on"):
            phone.choose(HEAD + NINE + TEN, DEBUG, phone="Pixel 10")

    def test_the_daily_app_needs_a_choice_only_when_several_are_ready(self):
        self.assertEqual(phone.choose(HEAD + TEN), "SERIAL10")
        self.assertEqual(phone.choose(HEAD + NINE + TEN, serial="SERIAL10"), "SERIAL10")
        self.assertEqual(phone.choose(HEAD + NINE + TEN, phone="pixel 10"), "SERIAL10")
        with self.assertRaisesRegex(phone.PhoneError, r"2 ready.*Pixel 9a.*Pixel 10"):
            phone.choose(HEAD + NINE + TEN)
        with self.assertRaisesRegex(phone.PhoneError, "Connected: none"):
            phone.choose(HEAD)

    def test_two_of_the_same_model_need_a_serial(self):
        twin = NINE.replace("SERIAL9", "SERIAL9B")
        with self.assertRaisesRegex(phone.PhoneError, "2 ready"):
            phone.choose(HEAD + NINE + twin, DEBUG)
        self.assertEqual(phone.choose(HEAD + NINE + twin, DEBUG, "SERIAL9B"), "SERIAL9B")

    def test_messages_never_show_a_serial(self):
        for arguments in ({}, {"serial": "SERIAL77"}, {"package": DEBUG, "serial": "SERIAL10"}):
            with self.subTest(arguments=arguments), self.assertRaises(phone.PhoneError) as caught:
                phone.choose(HEAD + NINE + TEN, **arguments)
            self.assertNotIn("SERIAL9", str(caught.exception))
            self.assertNotRegex(str(caught.exception), r"SERIAL\d")


class EveryToolSelectsAPhoneTest(unittest.TestCase):
    """A device tool that calls adb without a serial breaks as soon as a second phone is plugged in."""

    def tools(self, suffix):
        for path in sorted((ROOT / "tools").rglob("*" + suffix)):
            parts = path.relative_to(ROOT / "tools").parts
            if parts[0] in ("patches", "device") or "node_modules" in parts or "tests" in parts or path.name.startswith("test_"):
                continue
            yield path, path.read_text(encoding="utf-8-sig")

    def test_powershell_tools_name_the_serial(self):
        found = 0
        for path, text in self.tools(".ps1"):
            for number, line in enumerate(text.splitlines(), 1):
                for call in re.finditer(r"& \$(?:vhA|a)db (\S+)", line):
                    found += 1
                    self.assertIn(call[1], ("-s", "devices"), f"{path.name}:{number} calls adb without -s")
        self.assertGreater(found, 40)

    def test_python_tools_name_the_serial(self):
        found = 0
        for path, text in self.tools(".py"):
            for call in re.finditer(r"\[str\((?:ADB|adb|self\.adb_path)\),\s*['\"]([^'\"]+)", text):
                found += 1
                self.assertIn(call[1], ("-s", "devices"), f"{path.name} calls adb without -s")
        self.assertGreater(found, 5)


if __name__ == "__main__":
    unittest.main()
