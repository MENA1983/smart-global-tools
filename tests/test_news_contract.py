import json
import unittest
from pathlib import Path

from smart_news import export_verified_events, validate_event

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "data" / "examples" / "news-event.example.json"


class NewsContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.event = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_event_is_valid(self):
        self.assertEqual(validate_event(self.event), [])

    def test_invalid_url_is_rejected(self):
        event = dict(self.event, canonical_url="javascript:alert(1)")
        self.assertTrue(any("canonical_url" in error for error in validate_event(event)))

    def test_invalid_port_and_credentials_are_rejected(self):
        for url in ("https://example.com:99999/a", "https://user:pass@example.com/a"):
            event = dict(self.event, canonical_url=url)
            self.assertTrue(any("canonical_url" in error for error in validate_event(event)))

    def test_optional_source_updated_at_requires_timezone(self):
        valid = dict(self.event, source_updated_at="2026-12-29T11:00:00Z")
        self.assertEqual(validate_event(valid), [])
        invalid = dict(self.event, source_updated_at="2026-12-29T11:00:00")
        self.assertTrue(any("source_updated_at" in error for error in validate_event(invalid)))

    def test_timezone_is_required(self):
        event = dict(self.event, published_at="2026-12-11T10:00:00")
        self.assertTrue(any("published_at" in error for error in validate_event(event)))

    def test_confidence_is_bounded(self):
        event = dict(self.event, confidence=1.5)
        self.assertTrue(any("confidence" in error for error in validate_event(event)))

    def test_unassessed_confidence_is_valid_null(self):
        self.assertEqual(validate_event(dict(self.event, confidence=None)), [])

    def test_extreme_integer_confidence_is_rejected_without_overflow(self):
        event = dict(self.event, confidence=10 ** 10000)
        self.assertTrue(any("confidence" in error for error in validate_event(event)))

    def test_malformed_markets_are_rejected_without_exception(self):
        for markets in ([{}], {"macro": True}, ["macro", "macro"]):
            event = dict(self.event, markets=markets)
            self.assertTrue(any("markets" in error for error in validate_event(event)))

    def test_bridge_exports_only_verified_valid_events(self):
        pending = dict(self.event, verification_status="pending")
        rejected = dict(self.event, verification_status="rejected")
        invalid = dict(self.event, event_id="")
        result = export_verified_events([self.event, pending, rejected, invalid])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["event_id"], self.event["event_id"])

    def test_bridge_rejects_non_https_source_and_article_urls(self):
        http_source = dict(self.event)
        http_source["source"] = dict(self.event["source"], url="http://example.com/source")
        http_article = dict(self.event, canonical_url="http://example.com/article")
        self.assertEqual(export_verified_events([http_source, http_article]), [])

    def test_export_does_not_mutate_input(self):
        original = dict(self.event)
        export_verified_events([self.event])
        self.assertEqual(self.event, original)


if __name__ == "__main__":
    unittest.main()
