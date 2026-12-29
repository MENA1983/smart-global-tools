import unittest

from scripts.site_health import parse_metadata


class SiteHealthTests(unittest.TestCase):
    def test_metadata_attribute_order_is_irrelevant(self):
        html = """<html><head>
        <meta content="A useful page description" name="description">
        <link href="https://example.com/page" rel="canonical">
        <meta content="index,follow" name="robots">
        <title>Smart News</title>
        </head></html>"""
        result = parse_metadata(html)
        self.assertEqual(result["title"], "Smart News")
        self.assertEqual(result["description"], "A useful page description")
        self.assertEqual(result["canonical"], "https://example.com/page")
        self.assertEqual(result["robots"], "index,follow")

    def test_missing_metadata_is_reported_as_empty(self):
        result = parse_metadata("<html><head><title>  </title></head></html>")
        self.assertEqual(result["title"], "")
        self.assertEqual(result["description"], "")
        self.assertEqual(result["canonical"], "")


if __name__ == "__main__":
    unittest.main()
