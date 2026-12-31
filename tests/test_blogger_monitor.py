import unittest
from unittest.mock import patch

from scripts import blogger_monitor


ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>tag:blogger.com,1999:blog-1.post-101</id>
    <title>Market update &amp; analysis</title>
    <published>2026-12-29T08:30:00Z</published>
    <updated>2026-12-29T09:00:00+01:00</updated>
    <author><name>Smart Editor</name></author>
    <link rel="self" href="https://www.blogger.com/feeds/1/posts/default/101"/>
    <link rel="alternate" type="text/html" href="https://smartglobalcalculators.blogspot.com/2026/12/market-update.html"/>
    <content type="html">This body must not be copied into the monitor report.</content>
  </entry>
  <entry>
    <id>tag:blogger.com,1999:blog-1.post-102</id>
    <title>Second post</title>
    <published>2026-12-28T12:00:00Z</published>
    <link rel="alternate" href="https://evil.example/post"/>
  </entry>
</feed>
"""


class BloggerMonitorTests(unittest.TestCase):
    def test_atom_posts_capture_metadata_only_and_reject_external_links(self):
        posts = blogger_monitor.parse_public_posts(ATOM)
        self.assertEqual(len(posts), 2)
        self.assertEqual(posts[0]["title"], "Market update & analysis")
        self.assertEqual(posts[0]["url"], "https://smartglobalcalculators.blogspot.com/2026/12/market-update.html")
        self.assertEqual(posts[0]["published_at"], "2026-12-29T08:30:00Z")
        self.assertEqual(posts[0]["updated_at"], "2026-12-29T08:00:00Z")
        self.assertEqual(posts[1]["url"], "")
        self.assertNotIn("content", posts[0])
        self.assertNotIn("body", posts[0])

    def test_post_limit_is_bounded(self):
        with self.assertRaises(ValueError):
            blogger_monitor.parse_public_posts(ATOM, limit=51)
        with self.assertRaises(ValueError):
            blogger_monitor.parse_public_posts(ATOM, limit=True)

    @patch("scripts.blogger_monitor._fetch", return_value=(
        200, 0.12, b"<html><head><title>Smart</title><meta name='description' content='News'></head></html>",
        "https://smartglobalcalculators.blogspot.com/"
    ))
    def test_page_health_extracts_metadata(self, mocked_fetch):
        result = blogger_monitor.inspect_page(blogger_monitor.PAGE_URLS[0])
        self.assertEqual(result["health_state"], "healthy")
        self.assertEqual(result["title"], "Smart")
        self.assertTrue(result["description_present"])

    @patch("scripts.blogger_monitor._fetch", return_value=(
        200, 0.12, ATOM.encode("utf-8"), blogger_monitor.FEED_URL
    ))
    def test_feed_monitor_records_post_count(self, mocked_fetch):
        result = blogger_monitor.inspect_posts_feed()
        self.assertEqual(result["health_state"], "healthy")
        self.assertEqual(result["post_count"], 2)

    @patch("scripts.blogger_monitor._fetch", return_value=(
        200, 0.12, b"<html><title>Bad</title></html>", "https://evil.example/"
    ))
    def test_redirect_outside_blog_host_is_rejected(self, mocked_fetch):
        with self.assertRaises(RuntimeError):
            blogger_monitor.inspect_page(blogger_monitor.PAGE_URLS[0])

    def test_redirect_handler_allows_only_same_host_https(self):
        from urllib.error import HTTPError
        from urllib.request import Request

        handler = blogger_monitor._SameHostHTTPSRedirectHandler()
        request = Request(f"https://{blogger_monitor.BLOG_HOST}/original")
        allowed = handler.redirect_request(
            request, None, 301, "Moved", {}, f"https://{blogger_monitor.BLOG_HOST}/new"
        )
        self.assertIsNotNone(allowed)

        for target in (
            "https://evil.example/redirect",
            f"http://{blogger_monitor.BLOG_HOST}/insecure",
            f"https://{blogger_monitor.BLOG_HOST}:8443/other-port",
        ):
            with self.subTest(target=target):
                with self.assertRaises(HTTPError):
                    handler.redirect_request(request, None, 302, "Found", {}, target)

    @patch("scripts.blogger_monitor.inspect_posts_feed", return_value={
        "url": blogger_monitor.FEED_URL, "health_state": "healthy", "post_count": 36,
        "posts": [], "warnings": [],
    })
    def test_external_redirect_is_inconclusive_not_a_site_down_alert(self, mocked_feed):
        healthy_page = {
            "url": blogger_monitor.PAGE_URLS[1], "health_state": "healthy",
            "failures": [], "warnings": [],
        }

        def inspect(url):
            if url == blogger_monitor.PAGE_URLS[0]:
                raise blogger_monitor.RedirectPolicyError(
                    f"{url}: redirect_rejected_by_approved_blog_host (target_host=www.google.com)"
                )
            return healthy_page

        with patch("scripts.blogger_monitor.inspect_page", side_effect=inspect):
            report = blogger_monitor.build_report()

        self.assertEqual(report["overall_state"], "inconclusive")
        self.assertEqual(report["pages"][0]["health_state"], "inconclusive")
        self.assertEqual(report["pages"][0]["failures"], [])
        self.assertIn("target_host=www.google.com", report["pages"][0]["warnings"][0])


if __name__ == "__main__":
    unittest.main()
