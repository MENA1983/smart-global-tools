import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from smart_news.feeds import SOURCES, _SameHostHTTPSRedirectHandler, fetch_many, fetch_source, parse_feed_xml
from smart_news.validation import validate_event


RSS = b"""<?xml version="1.0"?>
<rss version="2.0"><channel><title>Example</title>
<item><title>Inflation update</title><link>https://example.gov/news/1</link>
<pubDate>Tue, 29 Dec 2026 10:00:00 GMT</pubDate>
<description><![CDATA[<p>Prices and <b>inflation</b> data.</p>]]></description></item>
</channel></rss>"""

ATOM = b"""<?xml version="1.0"?>
<feed xmlns="http://www.w3.org/2005/Atom">
<entry><title>Central bank statement</title>
<link rel="self" href="https://example.eu/feed/2"/>
<link rel="alternate" href="https://example.eu/press/2"/>
<published>2026-12-28T09:00:00Z</published><updated>2026-12-29T11:00:00Z</updated><summary>Policy statement</summary></entry>
</feed>"""


class FeedIntakeTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)

    def test_rss_event_is_valid_pending_and_confidence_is_unassessed(self):
        events = parse_feed_xml("federal_reserve", RSS, now=self.now)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["verification_status"], "pending")
        self.assertIsNone(events[0]["confidence"])
        self.assertIn("confidence_unassessed", events[0]["tags"])
        self.assertEqual(events[0]["summary"], "Prices and inflation data.")
        self.assertEqual(validate_event(events[0]), [])

    def test_atom_prefers_alternate_over_self_link(self):
        events = parse_feed_xml("ecb", ATOM, now=self.now)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["canonical_url"], "https://example.eu/press/2")
        self.assertEqual(events[0]["published_at"], "2026-12-28T09:00:00Z")
        self.assertEqual(events[0]["source_updated_at"], "2026-12-29T11:00:00Z")
        self.assertEqual(validate_event(events[0]), [])

    def test_event_id_is_stable_for_same_source_and_url(self):
        first = parse_feed_xml("sec", RSS, now=self.now)
        second = parse_feed_xml("sec", RSS, now=self.now)
        self.assertEqual(first[0]["event_id"], second[0]["event_id"])

    def test_missing_date_or_non_https_link_is_skipped(self):
        xml = b"""<rss><channel>
        <item><title>No date</title><link>https://example.gov/a</link></item>
        <item><title>Unsafe link</title><link>http://example.gov/b</link>
        <pubDate>Tue, 29 Dec 2026 10:00:00 GMT</pubDate></item>
        </channel></rss>"""
        self.assertEqual(parse_feed_xml("sec", xml, now=self.now), [])

    def test_atom_updated_without_published_is_not_mislabelled_as_publication(self):
        xml = b"""<feed xmlns="http://www.w3.org/2005/Atom">
        <entry><title>Updated item only</title>
        <link rel="alternate" href="https://example.eu/press/3"/>
        <updated>2026-12-29T11:00:00Z</updated><summary>Updated content</summary></entry>
        </feed>"""
        self.assertEqual(parse_feed_xml("ecb", xml, now=self.now), [])

    def test_redirect_handler_rejects_cross_host_and_non_https_before_follow(self):
        from urllib.error import HTTPError
        from urllib.request import Request
        handler = _SameHostHTTPSRedirectHandler("www.federalreserve.gov", 443)
        request = Request("https://www.federalreserve.gov/feeds/press_all.xml")
        with self.assertRaises(HTTPError):
            handler.redirect_request(
                request, None, 302, "Found", {}, "https://attacker.example/steal"
            )
        with self.assertRaises(HTTPError):
            handler.redirect_request(
                request, None, 302, "Found", {}, "http://www.federalreserve.gov/unsafe"
            )
        with self.assertRaises(HTTPError):
            handler.redirect_request(
                request, None, 302, "Found", {}, "https://www.federalreserve.gov:8443/unsafe"
            )

    def test_unknown_source_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_feed_xml("made_up", RSS, now=self.now)

    def test_invalid_xml_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_feed_xml("sec", b"<rss><item>")

    def test_oversized_feed_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_feed_xml("sec", b"x" * 2_000_001, now=self.now)

    def test_empty_html_headline_is_skipped_after_sanitization(self):
        xml = b"""<rss><channel><item>
        <title><![CDATA[<div><b></b></div>]]></title>
        <link>https://example.gov/empty</link>
        <pubDate>Tue, 29 Dec 2026 10:00:00 GMT</pubDate>
        <description><![CDATA[<p><span></span></p>]]></description>
        </item></channel></rss>"""
        self.assertEqual(parse_feed_xml("sec", xml, now=self.now), [])

    def test_naive_ingestion_clock_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_feed_xml("sec", RSS, now=datetime(2026, 12, 29, 12, 0))

    def test_fetch_does_not_accept_arbitrary_url(self):
        with self.assertRaises(ValueError):
            fetch_source("https://attacker.example/feed")

    def test_source_registry_contains_only_https(self):
        self.assertTrue(SOURCES)
        self.assertTrue(all(source.feed_url.startswith("https://") for source in SOURCES.values()))

    def test_official_bis_media_feed_is_allowlisted(self):
        source = SOURCES["bis_media"]
        self.assertEqual(source.name, "Bank for International Settlements - Media Releases")
        self.assertEqual(source.feed_url, "https://www.bis.org/doclist/all_pressrels.rss")
        self.assertIn("macro", source.markets)
        self.assertEqual(source.markets, ("macro", "forex", "bonds"))

    @patch("smart_news.feeds.fetch_source")
    def test_one_failed_source_does_not_stop_batch(self, mocked_fetch):
        mocked_fetch.side_effect = [RuntimeError("offline"), [{"event_id": "ok"}]]
        result = fetch_many(["ecb", "sec"])
        self.assertEqual(result["ecb"]["events"], [])
        self.assertEqual(result["ecb"]["error"], "offline")
        self.assertEqual(result["sec"]["events"], [{"event_id": "ok"}])
        self.assertIsNone(result["sec"]["error"])


if __name__ == "__main__":
    unittest.main()
