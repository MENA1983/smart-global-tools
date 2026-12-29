import tempfile
import unittest
from pathlib import Path

from smart_news.bridge import export_verified_events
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
        self.store.close()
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
        self.assertEqual(self.store.save_events([{"event_id": "bad"}]), {"inserted": 0, "skipped": 1})

    def test_status_filter_and_limit(self):
        self.store.save_events([self.event])
        self.assertEqual(len(self.store.list_events(status="pending")), 1)
        self.assertEqual(self.store.list_events(status="verified"), [])
        with self.assertRaises(ValueError):
            self.store.list_events(limit=0)

    def test_invalid_status_is_rejected_without_type_error(self):
        for status in ([], {}, 4):
            with self.subTest(status=status), self.assertRaises(ValueError):
                self.store.list_events(status=status)

    def test_manual_verification_requires_original_and_independent_evidence(self):
        self.store.save_events([self.event])
        with self.assertRaises(ValueError):
            self.store.review_event(
                self.event["event_id"], decision="verified", reviewer="editor",
                reason="Cross-check", evidence_urls=[self.event["canonical_url"]],
            )
        with self.assertRaises(ValueError):
            self.store.review_event(
                self.event["event_id"], decision="verified", reviewer="editor",
                reason="Same publisher subdomain is not independent.",
                evidence_urls=[
                    self.event["canonical_url"],
                    "https://www.example.org/another-story",
                ],
            )
        reviewed = self.store.review_event(
            self.event["event_id"], decision="verified", reviewer="editor",
            reason="Original report and independent confirmation agree.",
            evidence_urls=[
                self.event["canonical_url"],
                "https://independent-news.net/confirmation",
            ],
        )
        self.assertEqual(reviewed["verification_status"], "verified")
        self.assertIsNone(reviewed["confidence"])
        verified = self.store.list_events(status="verified")
        self.assertEqual(len(verified), 1)
        self.assertEqual(len(export_verified_events(verified)), 1)
        self.assertEqual(len(self.store.review_history(self.event["event_id"])), 1)
        with self.assertRaises(ValueError):
            self.store.review_event(
                self.event["event_id"], decision="rejected", reviewer="editor",
                reason="Cannot reverse a final decision", evidence_urls=[self.event["canonical_url"]],
            )

    def test_rejection_can_be_recorded_with_one_evidence_url(self):
        self.store.save_events([self.event])
        reviewed = self.store.review_event(
            self.event["event_id"], decision="rejected", reviewer="editor",
            reason="Source correction disproves the item.",
            evidence_urls=[self.event["canonical_url"]],
        )
        self.assertEqual(reviewed["verification_status"], "rejected")
        self.assertEqual(self.store.list_events(status="verified"), [])

    def test_in_memory_database_persists_across_operations(self):
        store = NewsStore(":memory:")
        try:
            self.assertEqual(store.save_events([self.event]), {"inserted": 1, "skipped": 0})
            self.assertEqual(store.get_event(self.event["event_id"]), self.event)
            self.assertEqual(len(store.list_events()), 1)
        finally:
            store.close()


if __name__ == "__main__":
    unittest.main()
