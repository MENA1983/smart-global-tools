import json
import unittest
from pathlib import Path

from smart_news.feeds import SOURCES

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "config" / "source-registry.json"


class SourceRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        cls.news_sources = {item["id"]: item for item in cls.registry["news_sources"]}

    def test_active_registry_and_feed_allowlist_match_exactly(self):
        active_ids = {
            source_id for source_id, source in self.news_sources.items()
            if source["status"].startswith("enabled")
        }
        self.assertEqual(active_ids, set(SOURCES))
        for source_id, feed in SOURCES.items():
            with self.subTest(source=source_id):
                self.assertEqual(self.news_sources[source_id]["endpoint"], feed.feed_url)

    def test_broad_macro_sources_do_not_claim_forex_or_bond_impact(self):
        for source_id in ("federal_reserve", "federal_reserve_monetary", "ecb", "bis_media", "bls_cpi"):
            with self.subTest(source=source_id):
                self.assertEqual(SOURCES[source_id].markets, ("macro",))

    def test_discovery_only_arab_central_banks_are_not_ingested(self):
        for source_id in ("cbe", "sama", "cbuae"):
            with self.subTest(source=source_id):
                self.assertEqual(self.news_sources[source_id]["status"], "discovery_only")
                self.assertNotIn(source_id, SOURCES)

    def test_market_data_candidates_are_not_claimed_as_active_quotes(self):
        for source in self.registry["market_data_sources"]:
            with self.subTest(source=source["id"]):
                self.assertIn("candidate", source["status"])
                self.assertNotIn(source["status"], {"enabled", "enabled_live_test_passed"})

    def test_blocked_sources_remain_disabled(self):
        self.assertEqual(self.registry["blocked_or_restricted"]["status"], "disabled")


if __name__ == "__main__":
    unittest.main()
