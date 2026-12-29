import json
import tempfile
import unittest
from pathlib import Path

from smart_news.feeds import parse_feed_xml
from smart_news.store import NewsStore

FEED = b"""<rss><channel><item><title>Rates update</title>
<link>https://example.org/rates</link>
<pubDate>Tue, 29 Dec 2026 10:00:00 GMT</pubDate>
<description>Central bank update</description></item></channel></rss>"""


class NewsStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = NewsStore(Path(self.temp.name) / "news.sqlite")
        self.event = parse_feed_xml("federal_reserve", FEED)[0]

    def tearDown(self):
        self.temp.cleanup()

    def test_insert_and_read_event(self):
        result = self.store.save_events([self.event])
        self.assertEqual(result, {"inserted": 1, "skipped": 0})
        self.assertEqual(self.store.get_event(self.event["event_id"]), self.event)

    def test_duplicate_is_not_overwritten(self):
        self.store.save_events([self.event])
        changed = dict(self.event, title="Changed headline")
        result = self.store.save_events([changed])
        self.assertEqual(result, {"inserted": 0, "skipped": 1})
        self.assertEqual(self.store.get_event(self.event["event_id"])["title"], "Rates update")

    def test_invalid_event_is_skipped(self):
        result = self.store.save_events([{"event_id": "bad"}])
        self.assertEqual(result, {"inserted": 0, "skipped": 1})

    def test_status_filter_and_limit(self):
        self.store.save_events([self.event])
        self.assertEqual(len(self.store.list_events(status="pending")), 1)
        self.assertEqual(self.store.list_events(status="verified"), [])
        with self.assertRaises(ValueError):
            self.store.list_events(limit=0)

    def test_invalid_status_is_rejected(self):
        with self.assertRaises(ValueError):
            self.store.list_events(status="published")


if __name__ == "__main__":
    unittest.main()
