"""The release UI smoke's steps, apart from ADB setup so host tests can run them (BUG-077).

This runs on the owner's daily app, so it leaves their tabs as it found them:
- The licences button exists only on a New Tab. If the current tab is a web page, one New Tab is
  opened for the check and closed again. Only that tab and the acceptance fixture tab are closed.
- Closing a selected tab selects a neighbour, which would load a restored page the owner was not on.
  So the original tab is selected first and the check's tab is closed from the background.
- Back is sent only while a sheet is open: on a page it would navigate, on a New Tab leave the app.
- Tab labels are page titles: they are read to find rows and never written to the report.
- Rows are counted while scrolling (landscape shows only a few). If the count disagrees with the
  panel's own, the check refuses instead of guessing which tab is which.
"""
import re
import time
import xml.etree.ElementTree as ET

from release_acceptance import Failure, media_playing, require

BLANK = "New tab"
CLOSE_PREFIX = "Close tab: "
FIXTURE_CLOSE = CLOSE_PREFIX + "Release fixture ready"
LICENCES_BUTTON = "Licences & notices"
SCRIM = "Close sheet"  # a sheet's background; not exposed when the sheet fills a portrait screen
HANDLE = "Drag handle"  # on every sheet, in both orientations
OPEN_TABS = re.compile(r"Open tabs: (\d+)$")


def box(node):
    numbers = list(map(int, re.findall(r"\d+", node.get("bounds", ""))))
    require(len(numbers) == 4 and numbers[2] > numbers[0] and numbers[3] > numbers[1], "Invalid node bounds")
    return numbers


def width(node):
    x1, _, x2, _ = box(node)
    return x2 - x1


def area(node):
    x1, y1, x2, y2 = box(node)
    return (x2 - x1) * (y2 - y1)


def encloses(outer, inner):
    a, b = box(outer), box(inner)
    return a[0] <= b[0] and a[1] <= b[1] and a[2] >= b[2] and a[3] >= b[3]


def has_text(text):
    return lambda node: node.get("text") == text


def is_tabs_button(node):
    return OPEN_TABS.match(node.get("content-desc", ""))


class UiSmoke:
    def __init__(self, device, package, activity, clock=time.monotonic, pause=time.sleep, patience=15):
        self.device, self.package, self.activity = device, package, activity
        self.clock, self.pause, self.patience = clock, pause, patience
        self.own_tab_open = False
        self.original = None

    def nodes(self):
        path = "/data/local/tmp/vh-release-smoke.xml"
        try:
            self.device.shell(f"uiautomator dump {path}")
            tree = ET.fromstring(self.device.shell(f"cat {path}"))
        except (Failure, ET.ParseError):
            return []  # "could not get idle state" while a page animates; callers retry
        finally:
            self.device.shell(f"rm -f {path}", check=False)
        return [node for node in tree.iter("node") if node.get("package") == self.package]

    def wait_for(self, read, what):
        deadline = self.clock() + self.patience
        while True:
            found = read(self.nodes())
            if found is not None:  # a childless XML element is falsy
                return found
            require(self.clock() < deadline, f"Expected release UI not found: {what}")
            self.pause(0.25)

    def wait(self, predicate, what):
        return self.wait_for(lambda nodes: next((n for n in nodes if predicate(n)), None), what)

    def tap(self, node):
        x1, y1, x2, y2 = box(node)
        self.device.shell(f"input tap {(x1 + x2) // 2} {(y1 + y2) // 2}")

    def close_sheets(self):
        for _ in range(6):
            if not any(n.get("content-desc") in (SCRIM, HANDLE) for n in self.nodes()):
                return
            self.device.shell("input keyevent KEYCODE_BACK")
            self.pause(1)  # a Back sent during the sheet's animation can be swallowed
        require(False, "A sheet stayed open after repeated Back")

    def tab_count(self, expected=None):
        def read(nodes):
            for node in nodes:
                match = is_tabs_button(node)
                if match and (expected is None or int(match.group(1)) == expected):
                    return int(match.group(1))
            return None
        return self.wait_for(read, "tab count")

    @staticmethod
    def visible_rows(nodes):
        """Top-to-bottom (close label node, row) pairs now on screen.

        A row is wider than its button, and is clickable unless it is the selected one. The sheet's
        full-screen background is also clickable and must never be taken for a row.
        """
        closes = sorted((n for n in nodes if n.get("content-desc", "").startswith(CLOSE_PREFIX)),
                        key=lambda n: box(n)[1])
        pairs = []
        for close in closes:
            around = [n for n in nodes if (n.get("clickable") == "true" or n.get("selected") == "true")
                      and n.get("content-desc") != SCRIM and encloses(n, close) and width(n) > 2 * width(close)]
            if around:
                pairs.append((close, min(around, key=area)))
        return pairs

    def open_panel(self, expected):
        """A fresh panel opens at its top, where its heading gives the app's own tab count."""
        self.close_sheets()
        self.tap(self.wait(is_tabs_button, "tabs button"))
        self.wait(has_text(f"Tabs ({expected})"), f"panel listing {expected} tabs")

    def swipe_list(self, nodes):
        """False when nothing scrolls. Stays mid-list, clear of the system's edge gestures and the
        close buttons on the right, and moves slowly to avoid a fling."""
        lists = [n for n in nodes if n.get("scrollable") == "true"]
        if not lists:
            return False
        x1, y1, _, y2 = box(max(lists, key=area))
        quarter = (y2 - y1) // 4
        self.device.shell(f"input swipe {x1 + 40} {y2 - quarter} {x1 + 40} {y1 + quarter} 800")
        self.pause(0.5)
        return True

    def scan(self, expected, want=None):
        """Walks an open panel from its top. Returns (selected index, the pair `want` accepted).

        `want(index, close_label)` stops the walk at the first row it accepts. Without one, every
        row must be counted. Rows are matched between screens by label, so identical neighbours can
        undercount; that refuses below rather than picking a row.
        """
        seen, selected, previous = [], None, None
        for _ in range(2 * expected + 4):
            nodes = self.wait_for(lambda found: found if self.visible_rows(found) else None, "tab rows")
            rows = self.visible_rows(nodes)
            labels = [close.get("content-desc") for close, _ in rows]
            overlap = next(k for k in range(min(len(seen), len(labels)), -1, -1)
                           if k == 0 or seen[-k:] == labels[:k])
            seen += labels[overlap:]
            base = len(seen) - len(labels)
            for offset, (_, row) in enumerate(rows):
                if row.get("selected") == "true":
                    selected = base + offset
            if want is not None:
                for offset, pair in enumerate(rows):
                    if want(base + offset, pair[0].get("content-desc")):
                        return selected, pair
            if len(seen) == expected or labels == previous:
                break
            previous = labels
            if not self.swipe_list(nodes):
                break
        require(len(seen) == expected and want is None, "Tab rows could not be matched; no tab was changed by this step")
        return selected, None

    def close_fixture_tab(self, count):
        self.open_panel(count)
        _, (close, _) = self.scan_for_fixture(count)
        self.tap(close)
        self.close_sheets()
        # The app replaces a last closed tab with a blank one, so a lone tab stays one tab.
        remaining = max(count - 1, 1)
        self.tab_count(remaining)
        return remaining

    def scan_for_fixture(self, count):
        try:
            found = self.scan(count, want=lambda _, label: label == FIXTURE_CLOSE)
        except Failure as error:
            raise Failure(f"Acceptance's fixture tab not found ({error})")
        return found

    def reveal_licences_button(self):
        """On a New Tab, expanded Tools in landscape can push the button below the page's fold."""
        for _ in range(8):
            nodes = self.wait_for(lambda found: found if any(is_tabs_button(n) for n in found) else None, "main screen")
            button = next((n for n in nodes if has_text(LICENCES_BUTTON)(n)), None)
            if button is not None:
                return button
            lists = [n for n in nodes if n.get("scrollable") == "true"]
            require(lists, "Licences button not on screen and nothing scrolls")
            self.swipe_list([max(lists, key=lambda n: box(n)[1])])  # the page, below the browser's bars
        require(False, "Licences button not found on the New Tab page")

    def open_own_tab(self, count):
        self.open_panel(count)
        self.original, _ = self.scan(count)
        require(self.original is not None, "No selected tab found")
        self.open_panel(count)  # back at the top, where the New tab button is
        nodes = self.nodes()
        labels = [n for n in nodes if n.get("text") == BLANK]
        require(labels, "New tab button not found")
        label = min(labels, key=lambda n: box(n)[1])
        button = min((n for n in nodes if n.get("clickable") == "true" and encloses(n, label)), key=area)
        require(button.get("enabled") == "true", "Tab limit reached; no tab opened")
        self.own_tab_open = True
        self.tap(button)
        self.tab_count(count + 1)

    def close_own_tab(self, count):
        original = self.original
        self.open_panel(count + 1)
        _, (_, row) = self.scan(count + 1, want=lambda index, _: index == original)
        self.tap(row)
        self.wait(is_tabs_button, "panel closed on the original tab")  # selecting a row closes the panel
        self.open_panel(count + 1)
        selected, (close, row) = self.scan(count + 1, want=lambda index, _: index == count)
        require(selected == original, "Original tab did not become selected")
        require(close.get("content-desc") == CLOSE_PREFIX + BLANK and row.get("selected") != "true",
                "The last tab is not the tab this check opened")
        self.tap(close)
        self.close_sheets()
        self.tab_count(count)
        self.own_tab_open = False
        self.open_panel(count)
        selected, _ = self.scan(count)
        require(selected == original, "Selected tab changed when the check's tab closed")
        self.close_sheets()

    def check_licences(self):
        self.tap(self.reveal_licences_button())
        self.wait(has_text("Licences and notices"), "licences panel")
        self.tap(self.wait(has_text("Licence text"), "licence text button"))
        self.wait(lambda n: "Mozilla Public License" in n.get("text", ""), "MPL text")
        self.close_sheets()

    def try_to_close_own_tab(self, count):
        """A failed check must not leave its tab in the owner's profile. own_tab_open reports if it did."""
        if self.own_tab_open:
            try:
                self.close_own_tab(count)
            except Failure:
                pass

    def run(self, fixture_tab):
        """Returns the checks done. Refuses before any input if media plays or the phone is locked."""
        require(not media_playing(self.device, self.package), "Release app is playing media")
        require("isKeyguardShowing=true" not in self.device.shell("dumpsys window"), "Phone is locked")
        self.device.shell(f"am start -W -n {self.package}/{self.activity}")
        self.close_sheets()
        count = self.tab_count()
        checks = []
        if fixture_tab:
            count = self.close_fixture_tab(count)
            checks.append("fixture tab closed")
        try:
            # Any non-web tab already current can hold the check; a web page cannot be scrolled safely.
            if not any(has_text(LICENCES_BUTTON)(n) for n in self.nodes()):
                self.open_own_tab(count)
            self.check_licences()
        except Failure:
            self.try_to_close_own_tab(count)
            raise
        checks += ["offline licences panel", "MPL licence text"]
        if self.own_tab_open:
            self.close_own_tab(count)
            checks.append("check's own tab closed, original tab selected again")
        self.tab_count(count)
        require(not media_playing(self.device, self.package), "Media started during the check")
        return checks
