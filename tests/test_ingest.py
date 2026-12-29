import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from smart_news.ingest import run_ingestion
from smart_news.feeds import parse_feed_xml
from smart_news.store import NewsStore

FEED = b"""<rss><channel><item><title>Rates update</title>
<link>https://example.org/rates</link>
<pubDate>Tue, 29 Dec 2026 10:00:00 GMT</pubDate>
<description>Central bank update</description></item></channel></rss>"""


class IngestionRunnerTests(unittest.TestCase):
    def test_runner_persists_fetched_events_as_pending(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "news.sqlite"
            event = parse_feed_xml("federal_reserve", FEED)[0]
            with patch("smart_news.ingest.fetch_many", return_value={
                "federal_reserve": {"events": [event], "error": None}
            }):
                report = run_ingestion(database, ["federal_reserve"])
            self.assertEqual(report["events_inserted"], 1)
            self.assertEqual(report["sources_succeeded"], 1)
            self.assertEqual(report["verification_policy"], "all_ingested_events_remain_pending")
            store = NewsStore(database)
            try:
                self.assertEqual(store.get_event(event["event_id"])["verification_status"], "pending")
            finally:
                store.close()

    def test_runner_is_idempotent_and_reports_duplicates(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "news.sqlite"
            event = parse_feed_xml("federal_reserve", FEED)[0]
            with patch("smart_news.ingest.fetch_many", return_value={
                "federal_reserve": {"events": [event], "error": None}
            }):
                first = run_ingestion(database, ["federal_reserve"])
                second = run_ingestion(database, ["federal_reserve"])
            self.assertEqual(first["events_inserted"], 1)
            self.assertEqual(second["events_inserted"], 0)
            self.assertEqual(second["events_duplicate"], 1)
            self.assertEqual(second["events_invalid"], 0)

    def test_runner_reports_validation_reasons_for_skipped_items(self):
        with tempfile.TemporaryDirectory() as folder:
            invalid = parse_feed_xml("federal_reserve", FEED)[0]
            invalid["title"] = ""
            with patch("smart_news.ingest.fetch_many", return_value={
                "federal_reserve": {"events": [invalid], "error": None}
            }):
                report = run_ingestion(Path(folder) / "news.sqlite", ["federal_reserve"])
            self.assertEqual(report["events_invalid"], 1)
            self.assertEqual(report["events_invalid_reasons"], {"title": 1})
            self.assertEqual(report["events_duplicate"], 0)

    def test_runner_reports_source_failures_without_crashing(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch("smart_news.ingest.fetch_many", return_value={
                "ecb": {"events": [], "error": "offline"}
            }):
                report = run_ingestion(Path(folder) / "news.sqlite", ["ecb"])
            self.assertEqual(report["sources_failed"], {"ecb": "offline"})
            self.assertEqual(report["events_inserted"], 0)


if __name__ == "__main__":
    unittest.main()
