"""Host tests for the release UI smoke against a fake app.

The fake copies TabManager's close rules and the node shape dumped from the real panel on the
Pixel 9a: clickable wrappers around unclickable labels, a heading that scrolls away, rows clipped
at the bottom of the sheet, a selected row that is not clickable, a short landscape viewport, and a
full-height portrait sheet whose background is not exposed.
"""
from pathlib import Path
import re
import sys
import unittest
from xml.sax.saxutils import quoteattr

sys.path.insert(0, str(Path(__file__).resolve().parent))
from release_acceptance import Failure  # noqa: E402
from ui_smoke_flow import UiSmoke  # noqa: E402

PACKAGE = "com.voidhorizon.browser"
FIXTURE = {"title": "Release fixture ready", "url": "http://localhost:8721/release.html"}
LANDSCAPE = 830  # the real panel's list was 826 px tall, fitting its header and about two rows
PORTRAIT = 2000
ROW = 180
HEADER = 500


def page(title):
    return {"title": title, "url": f"https://example.com/{title}"}


def blank():
    return {"title": "", "url": ""}


class FakeApp:
    def __init__(self, tabs, selected=0, limit=30, viewport=PORTRAIT):
        self.tabs, self.selected, self.limit, self.viewport = tabs, selected, limit, viewport
        self.activated, self.sheets, self.inputs = [], [], []
        self.page_backs = self.scrim_taps = 0
        self.swallow_backs = 0
        self.scroll = self.page_scroll = self.licences_fold = 0
        self.panel_breaks_after_new = False
        self.playing = self.locked = self.licence_text_missing = False
        self.screen = []

    def label(self, tab):
        return tab["title"] or tab["url"] or "New tab"

    def node(self, top, bottom, left=0, right=1000, **attrs):
        attrs = {"package": PACKAGE, "bounds": f"[{left},{top}][{right},{bottom}]", **attrs}
        return {key.replace("_", "-"): value for key, value in attrs.items()}

    def clipped(self, nodes):
        """List content is scrolled, then clipped to the sheet's list like the real dump."""
        kept = []
        for node in nodes:
            left, top, right, bottom = self.edges(node)
            top, bottom = top - self.scroll, bottom - self.scroll
            top, bottom = max(top, 0), min(bottom, self.viewport)
            if bottom > top:
                kept.append({**node, "bounds": f"[{left},{top}][{right},{bottom}]"})
        return kept

    def panel(self):
        enabled = "true" if len(self.tabs) < self.limit else "false"
        heading = "Tabs (?)" if self.panel_breaks_after_new and not self.tabs[-1]["url"] else f"Tabs ({len(self.tabs)})"
        content = [self.node(20, 110, right=700, text=heading),
                   self.node(10, 120, left=800, clickable="true", enabled=enabled, action="new"),
                   self.node(30, 100, left=820, right=980, text="New tab")]
        for index, tab in enumerate(self.tabs):
            top = HEADER + index * ROW
            chosen = index == self.selected
            content += [self.node(top, top + 160, clickable="false" if chosen else "true", action=f"select:{index}",
                                  selected="true" if chosen else "false"),
                        self.node(top + 20, top + 90, right=800, text=self.label(tab)),
                        self.node(top + 10, top + 150, left=880, clickable="true", action=f"close:{index}"),
                        self.node(top + 10, top + 150, left=880, content_desc=f"Close tab: {self.label(tab)}")]
        self.content_height = HEADER + len(self.tabs) * ROW
        return self.sheet_marks() + \
            [self.node(0, self.viewport, scrollable="true" if self.content_height > self.viewport else "false")] + \
            self.clipped(content)

    def sheet_marks(self):
        """A sheet always has a drag handle. Only a sheet shorter than the screen shows its background."""
        marks = [self.node(0, 10, left=450, right=550, content_desc="Drag handle")]
        if self.viewport == LANDSCAPE:
            marks.append(self.node(0, self.viewport, content_desc="Close sheet", clickable="true", action="scrim"))
        return marks

    def render(self):
        sheet = self.sheets[-1] if self.sheets else None
        if sheet is None:
            nodes = [self.node(0, 50, content_desc=f"Open tabs: {len(self.tabs)}", clickable="true", action="panel"),
                     self.node(0, 90, scrollable="true"), self.node(100, 1000, scrollable="true")]
            if not self.tabs[self.selected]["url"] and self.page_scroll >= self.licences_fold:
                nodes += [self.node(100, 150, clickable="true", action="licences"),
                          self.node(100, 150, text="Licences & notices")]
        elif sheet == "tabs":
            nodes = self.panel()
        elif sheet == "licences":
            nodes = self.sheet_marks() + [self.node(100, 150, text="Licences and notices")]
            if not self.licence_text_missing:
                nodes += [self.node(200, 250, clickable="true", action="text"), self.node(200, 250, text="Licence text")]
        else:
            nodes = self.sheet_marks() + [self.node(100, 150, text="Mozilla Public License 2.0")]
        self.screen = nodes
        body = "".join("<node " + " ".join(f"{key}={quoteattr(value)}" for key, value in n.items() if key != "action") + "/>"
                       for n in nodes)
        return f"<hierarchy>{body}</hierarchy>"

    def press(self, action):
        if action == "scrim":
            self.scrim_taps += 1
            self.sheets.pop()
        elif action == "panel":
            self.sheets.append("tabs")
            self.scroll = 0
        elif action == "licences":
            self.sheets.append("licences")
        elif action == "text":
            self.sheets.append("text")
        elif action == "new":
            self.tabs.append(blank())
            self.selected = len(self.tabs) - 1
            self.sheets.pop()
        elif action.startswith("select:"):
            self.selected = int(action.split(":")[1])
            self.activated.append(self.tabs[self.selected])
            self.sheets.pop()
        elif action.startswith("close:"):
            index = int(action.split(":")[1])
            was_selected = index == self.selected
            self.tabs.pop(index)
            if not self.tabs:
                self.tabs.append(blank())
            if was_selected:
                self.selected = min(index, len(self.tabs) - 1)
                self.activated.append(self.tabs[self.selected])
            elif index < self.selected:
                self.selected -= 1

    def shell(self, command, timeout=120, check=True):
        if command.startswith("uiautomator dump"):
            self.dumped = self.render()
        elif command.startswith("cat "):
            return self.dumped
        elif command == "dumpsys media_session":
            state = "PLAYING" if self.playing else "NONE"
            return f"    tag (userId=0)\n    {PACKAGE}/x (userId=0)\n      state=PlaybackState {{state={state}(0)}}\n"
        elif command == "dumpsys window":
            return f"isKeyguardShowing={'true' if self.locked else 'false'}"
        elif command.startswith("input tap "):
            self.inputs.append(command)
            x, y = map(int, command.split()[2:])
            under = [n for n in self.screen if n.get("clickable") == "true" and self.contains(n, x, y)]
            if under:
                self.press(min(under, key=self.area)["action"])
        elif command.startswith("input swipe "):
            self.inputs.append(command)
            _, start, _, end, _ = map(int, command.split()[2:])
            if self.sheets:
                self.scroll = max(0, min(self.scroll + start - end, max(0, self.content_height - self.viewport)))
            elif start > 90:  # the page's list, not the browser's bars above it
                self.page_scroll += 1
        elif command == "input keyevent KEYCODE_BACK":
            self.inputs.append(command)
            if self.swallow_backs:
                self.swallow_backs -= 1
            elif self.sheets:
                self.sheets.pop()
            else:
                self.page_backs += 1
        return ""

    @staticmethod
    def edges(node):
        return tuple(map(int, re.findall(r"\d+", node["bounds"])))

    def contains(self, node, x, y):
        left, top, right, bottom = self.edges(node)
        return left <= x < right and top <= y < bottom

    def area(self, node):
        left, top, right, bottom = self.edges(node)
        return (right - left) * (bottom - top)


def smoke(app):
    ticks = iter(range(0, 1000000))
    return UiSmoke(app, PACKAGE, "x.MainActivity", clock=lambda: next(ticks), pause=lambda seconds: None, patience=40)


class ReleaseUiSmokeTest(unittest.TestCase):
    def assert_settled(self, app):
        self.assertEqual(app.page_backs, 0, "a Back reached the page")
        self.assertEqual(app.sheets, [], "a sheet stayed open")
        self.assertEqual(app.scrim_taps, 0, "the sheet's background was taken for a row")

    def test_web_page_tab_gets_its_own_new_tab_and_ends_where_it_started(self):
        one, two, three = page("one"), page("two"), page("three")
        app = FakeApp([one, two, three], selected=1)
        checks = smoke(app).run(fixture_tab=False)
        self.assertEqual(app.tabs, [one, two, three])
        self.assertIs(app.tabs[app.selected], two)
        self.assertIn("MPL licence text", checks)
        self.assert_settled(app)

    def test_landscape_rows_are_found_by_scrolling(self):
        tabs = [page("one"), page("two"), page("three")]
        for selected in range(3):
            with self.subTest(selected=selected):
                app = FakeApp(list(tabs), selected=selected, viewport=LANDSCAPE)
                smoke(app).run(fixture_tab=False)
                self.assertEqual(app.tabs, tabs)
                self.assertEqual(app.selected, selected)
                self.assert_settled(app)

    def test_many_tabs_in_landscape_with_repeated_titles(self):
        tabs = [page("a"), page("b"), page("a"), page("c"), page("a"), page("d"), page("e"), page("f")]
        app = FakeApp(list(tabs), selected=5, viewport=LANDSCAPE)
        smoke(app).run(fixture_tab=False)
        self.assertEqual(app.tabs, tabs)
        self.assertEqual(app.selected, 5)
        self.assert_settled(app)

    def test_rows_that_cannot_be_matched_refuse_before_opening_a_tab(self):
        tabs = [{"title": "same", "url": "https://example.com/"} for _ in range(12)]
        app = FakeApp(list(tabs), selected=4, viewport=LANDSCAPE)
        tool = smoke(app)
        with self.assertRaisesRegex(Failure, "could not be matched"):
            tool.run(fixture_tab=False)
        self.assertEqual(len(app.tabs), 12)
        self.assertFalse(tool.own_tab_open)
        self.assertEqual(app.activated, [])

    def test_closing_its_own_tab_never_activates_a_tab_the_owner_was_not_on(self):
        one, two, three = page("one"), page("two"), page("three")
        app = FakeApp([one, two, three], selected=0, viewport=LANDSCAPE)
        smoke(app).run(fixture_tab=False)
        self.assertEqual(app.activated, [one])

    def test_bug077_repro_fixture_closed_and_a_web_page_remains(self):
        owner = page("owner")
        app = FakeApp([owner, FIXTURE], selected=1)
        checks = smoke(app).run(fixture_tab=True)
        self.assertEqual(app.tabs, [owner])
        self.assertEqual(checks[0], "fixture tab closed")
        self.assert_settled(app)

    def test_fixture_found_below_the_fold_in_landscape(self):
        one, two, three = page("one"), page("two"), page("three")
        app = FakeApp([one, two, three, FIXTURE], selected=3, viewport=LANDSCAPE)
        smoke(app).run(fixture_tab=True)
        self.assertEqual(app.tabs, [one, two, three])
        self.assert_settled(app)

    def test_fixture_step_stays_strict_and_changes_nothing_when_absent(self):
        owner = page("owner")
        app = FakeApp([owner])
        with self.assertRaisesRegex(Failure, "fixture tab"):
            smoke(app).run(fixture_tab=True)
        self.assertEqual(app.tabs, [owner])

    def test_new_tab_already_current_opens_nothing(self):
        owner = page("owner")
        new = blank()
        app = FakeApp([owner, new], selected=1)
        tool = smoke(app)
        tool.run(fixture_tab=False)
        self.assertEqual(app.tabs, [owner, new])
        self.assertIs(app.tabs[app.selected], new)
        self.assertFalse(tool.own_tab_open)
        self.assert_settled(app)

    def test_the_owners_own_blank_tabs_are_kept(self):
        mine, owner = blank(), page("owner")
        app = FakeApp([mine, owner], selected=1)
        smoke(app).run(fixture_tab=False)
        self.assertEqual(len(app.tabs), 2)
        self.assertIs(app.tabs[0], mine)
        self.assertIs(app.tabs[1], owner)
        self.assertIs(app.tabs[app.selected], owner)

    def test_a_lone_tab_works_the_same(self):
        only = page("only")
        app = FakeApp([only])
        smoke(app).run(fixture_tab=False)
        self.assertEqual(app.tabs, [only])
        self.assert_settled(app)

    def test_tab_limit_refuses_and_opens_nothing(self):
        tabs = [page("a"), page("b")]
        app = FakeApp(list(tabs), limit=2)
        tool = smoke(app)
        with self.assertRaisesRegex(Failure, "Tab limit"):
            tool.run(fixture_tab=False)
        self.assertEqual(app.tabs, tabs)
        self.assertFalse(tool.own_tab_open)

    def test_playing_media_refuses_before_any_input(self):
        app = FakeApp([page("a")])
        app.playing = True
        with self.assertRaisesRegex(Failure, "playing media"):
            smoke(app).run(fixture_tab=False)
        self.assertEqual(app.inputs, [])

    def test_locked_phone_refuses_before_any_input(self):
        app = FakeApp([page("a")])
        app.locked = True
        with self.assertRaisesRegex(Failure, "locked"):
            smoke(app).run(fixture_tab=False)
        self.assertEqual(app.inputs, [])

    def test_a_swallowed_back_is_retried_without_reaching_the_page(self):
        app = FakeApp([page("a")])
        app.swallow_backs = 1
        smoke(app).run(fixture_tab=False)
        self.assert_settled(app)

    def test_a_sheet_left_open_by_the_owner_is_closed_first(self):
        app = FakeApp([page("a")])
        app.sheets = ["tabs"]
        smoke(app).run(fixture_tab=False)
        self.assert_settled(app)

    def test_a_failed_check_closes_its_own_tab_and_restores_the_selection(self):
        one, two = page("one"), page("two")
        app = FakeApp([one, two], selected=0)
        app.licence_text_missing = True
        tool = smoke(app)
        with self.assertRaisesRegex(Failure, "licence text"):
            tool.run(fixture_tab=False)
        self.assertFalse(tool.own_tab_open)
        self.assertEqual(app.tabs, [one, two])
        self.assertEqual(app.selected, 0)
        self.assert_settled(app)

    def test_a_tab_it_could_not_close_is_reported_with_the_original_failure(self):
        owner = page("owner")
        app = FakeApp([owner])
        app.licence_text_missing = app.panel_breaks_after_new = True
        tool = smoke(app)
        with self.assertRaisesRegex(Failure, "licence text"):
            tool.run(fixture_tab=False)
        self.assertTrue(tool.own_tab_open)
        self.assertEqual(tool.original, 0)
        self.assertIs(app.tabs[0], owner)

    def test_a_licences_button_below_the_fold_is_scrolled_to(self):
        owner = page("owner")
        app = FakeApp([owner], viewport=LANDSCAPE)
        app.licences_fold = 3
        tool = smoke(app)
        checks = tool.run(fixture_tab=False)
        self.assertIn("MPL licence text", checks)
        self.assertEqual(app.tabs, [owner])
        self.assert_settled(app)

    def test_a_button_never_found_still_cleans_up(self):
        owner = page("owner")
        app = FakeApp([owner], viewport=LANDSCAPE)
        app.licences_fold = 99
        tool = smoke(app)
        with self.assertRaisesRegex(Failure, "Licences button"):
            tool.run(fixture_tab=False)
        self.assertEqual(app.tabs, [owner])
        self.assertFalse(tool.own_tab_open)


if __name__ == "__main__":
    unittest.main()
