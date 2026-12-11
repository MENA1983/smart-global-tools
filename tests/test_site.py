import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.title_parts = []
        self.in_title = False
        self.external_scripts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "title":
            self.in_title = True
        if tag == "script" and attrs.get("src"):
            self.external_scripts.append(attrs["src"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)


class SmartSiteSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = INDEX.read_text(encoding="utf-8")
        cls.parser = SiteParser()
        cls.parser.feed(cls.html)

    def test_index_exists_and_has_english_document_language(self):
        self.assertTrue(INDEX.is_file())
        self.assertIn('<html lang="en">', self.html.lower())

    def test_page_has_product_title(self):
        title = " ".join(self.parser.title_parts).strip()
        self.assertEqual(title, "Smart Global Tools – All-in-One Online Utilities")

    def test_percentage_calculator_controls_exist(self):
        self.assertTrue({"num", "per", "result"}.issubset(self.parser.ids))
        self.assertIn("function calc()", self.html)
        self.assertIn('onclick="calc()"', self.html)

    def test_share_and_copy_actions_are_defined(self):
        self.assertIn("function share(p)", self.html)
        self.assertIn("function copyLink()", self.html)
        self.assertIn("onclick=\"copyLink()\"".replace("\\", ""), self.html)

    def test_page_does_not_load_remote_script_files(self):
        self.assertEqual(self.parser.external_scripts, [])


if __name__ == "__main__":
    unittest.main()
