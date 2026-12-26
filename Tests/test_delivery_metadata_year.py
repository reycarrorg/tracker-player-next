"""Release year agreement across supported metadata fields."""
import unittest

from delivery_metadata import metadata


class YearTests(unittest.TestCase):
    def year(self, date="", year="", release_year=""):
        return metadata({
            "workbook": "Example", "era": "Example",
            "fields": {"Release Date": date, "Year": year, "Release Year": release_year}
        })["year"]

    def test_iso_agrees_with_integer(self):
        self.assertEqual(self.year("2024-02-29", 2024), "2024")

    def test_short_month_agrees_with_year(self):
        self.assertEqual(self.year("Mar 01, 2024", " 2024 "), "2024")

    def test_full_month_agrees_with_iso(self):
        self.assertEqual(self.year("March 01, 2024", "", "2024-03-01"), "2024")

    def test_conflicting_years(self):
        self.assertEqual(self.year("2024-02-29", 2024, "2023"), "")

    def test_invalid_date_is_not_overridden(self):
        self.assertEqual(self.year("2023-02-29", "2023"), "")

    def test_unknown_date_is_not_guessed(self):
        self.assertEqual(self.year("spring 2024", "2024"), "")

    def test_empty_and_placeholder_values(self):
        self.assertEqual(self.year("?", "N/A", "-"), "")
        self.assertEqual(self.year("N/A", 2024), "2024")
        self.assertEqual(self.year("   ", 2024), "2024")
        self.assertEqual(self.year("\u2014", 2024), "2024")

    def test_leading_zero_years(self):
        self.assertEqual(self.year("0007-01-01", "0007"), "0007")
