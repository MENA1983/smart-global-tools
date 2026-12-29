import unittest

from smart_news.export_queue import build_review_queue
from smart_news.feeds import parse_feed_xml


FEED = b"""<rss><channel><item><title>Rates update</title>
<link>https://example.org/rates</link>
<pubDate>Tue, 29 Dec 2026 10:00:00 GMT</pubDate>
<description>Central bank update</description></item></channel></rss>"""


class ReviewQueueTests(unittest.TestCase):
    def test_queue_contains_only_valid_pending_events(self):
        pending = parse_feed_xml("federal_reserve", FEED)[0]
        verified = dict(pending, event_id="verified-event", verification_status="verified")
        invalid = dict(pending, event_id="invalid-event", title="")
        queue = build_review_queue([pending, verified, invalid])
        self.assertEqual(len(queue), 1)
        self.assertEqual(queue[0]["event_id"], pending["event_id"])
        self.assertEqual(queue[0]["review_state"], "pending_human_review")
        self.assertIsNone(queue[0]["confidence"])


if __name__ == "__main__":
    unittest.main()
