import unittest
from datetime import date, datetime

import sync

ROW = '<h5 class="date">{}</h5><span class="name">{}</span>'
PAGE = ('<div id="tab-panel-releases-by-date">'
        '<h3 class="release-table-title">Premiere</h3>' + ROW.format("01 May 2027", "UK")
        + '<h3 class="release-table-title">Theatrical</h3>' + ROW.format("02 Jun 2027", "France")
        + ROW.format("09 Jul 2027", "UK") + ROW.format("10 Sep 2027", "UK")
        + '<div id="tab-panel-releases-by-country">' + ROW.format("01 Jan 2000", "UK"))


class SyncTest(unittest.TestCase):
    def test_releases(self):
        self.assertEqual(sync.parse_releases(PAGE, "UK", ["Theatrical"]), {"Theatrical": date(2027, 7, 9)})
        self.assertIsNone(sync.parse_releases("<html>", "UK", ["Theatrical"]))

    def test_watchlist(self):
        page = '<div data-item-name="A &amp; B (2027)" data-item-slug="a-b"></div><a class="next" href="/u/watchlist/page/2/">'
        self.assertEqual(sync.parse_watchlist(page), ([("a-b", "A & B (2027)")], "/u/watchlist/page/2/"))

    def test_year_filter(self):
        today = date(2026, 12, 2)
        self.assertTrue(sync.maybe_upcoming("No Year", today))
        self.assertTrue(sync.maybe_upcoming("X (2025)", today))
        self.assertFalse(sync.maybe_upcoming("X (2024)", today))

    def test_ics(self):
        ics = sync.to_ics([(date(2027, 7, 9), "x", "One, Two; " + "é" * 80, "Theatrical")], datetime(2026, 12, 2))
        self.assertIn("DTSTART;VALUE=DATE:20270709\r\n", ics)
        self.assertIn(r"One\, Two\;", ics)
        self.assertTrue(all(len(line.encode()) <= 75 for line in ics.split("\r\n")))


if __name__ == "__main__":
    unittest.main()
