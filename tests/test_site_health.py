import unittest
from unittest.mock import patch

from scripts.site_health import inspect_page, parse_metadata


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

    @patch("scripts.site_health.fetch", return_value=(429, 0.2, b"rate limited"))
    def test_http_429_is_inconclusive_not_site_down(self, mocked_fetch):
        result = inspect_page("https://example.com")
        self.assertEqual(result["health_state"], "inconclusive")
        self.assertEqual(result["status"], 429)
        self.assertEqual(result["failures"], [])
        self.assertIn("http_rate_limited_429_inconclusive", result["warnings"])


if __name__ == "__main__":
    unittest.main()
