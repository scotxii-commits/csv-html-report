import unittest

from csv_html_report import build_html, column_stats

HEADER = ["product", "qty", "price"]
DATA = [
    ["Coffee beans 1kg", "10", "12.50"],
    ["Tea & herbs <mix>", "4", "7.25"],
    ["Sugar", "", "1.00"],
]


class StatsTests(unittest.TestCase):
    def test_numeric_columns_only(self):
        stats = column_stats(HEADER, DATA)
        self.assertEqual(set(stats), {"qty", "price"})

    def test_stats_values(self):
        stats = column_stats(HEADER, DATA)
        self.assertEqual(stats["qty"]["count"], 2)  # empty cell skipped
        self.assertEqual(stats["qty"]["sum"], 14)
        self.assertEqual(stats["qty"]["avg"], 7)
        self.assertEqual(stats["price"]["min"], 1.00)
        self.assertEqual(stats["price"]["max"], 12.50)

    def test_mixed_column_not_numeric(self):
        stats = column_stats(["code"], [["123"], ["abc"]])
        self.assertEqual(stats, {})


class HtmlTests(unittest.TestCase):
    def test_html_escaping(self):
        page = build_html(HEADER, DATA, "Sales <Report>")
        self.assertIn("Tea &amp; herbs &lt;mix&gt;", page)
        self.assertIn("<title>Sales &lt;Report&gt;</title>", page)
        self.assertNotIn("<mix>", page)

    def test_summary_and_rows_present(self):
        page = build_html(HEADER, DATA, "Sales")
        self.assertIn("Numeric summary", page)
        self.assertIn("3 rows", page)
        self.assertIn("Coffee beans 1kg", page)


if __name__ == "__main__":
    unittest.main()
