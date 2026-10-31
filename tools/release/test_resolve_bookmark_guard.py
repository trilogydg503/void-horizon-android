"""The resolver only passes one of the two reviewed choices to the no-Activity runner."""
import unittest
from resolve_bookmark_guard import instrument_args, set_aside_names


class ResolveBookmarkGuardTest(unittest.TestCase):
    def test_reviewed_choices_only(self):
        for choice in ('restore', 'keep-current'):
            args = instrument_args(choice)
            self.assertEqual(choice, args[args.index('vhBookmarkGuardLeftover') + 1])
            self.assertIn('com.voidhorizon.browser.BookmarkGuardLifecycleTest', args)
            self.assertIn('com.voidhorizon.browser.BookmarkGuardCleanup', args)
            self.assertNotIn('uninstall', args)
            self.assertNotIn('clear', args)
        for choice in ('', 'RESTORE', 'restore; rm', None):
            with self.assertRaises(ValueError):
                instrument_args(choice)

    def test_set_aside_listing(self):
        listing = 'vh-owner-session.json\nvh-bookmarks-set-aside-12\nvh-bookmarks-set-aside-x\n'
        self.assertEqual(['vh-bookmarks-set-aside-12'], set_aside_names(listing))


if __name__ == '__main__':
    unittest.main()
