import json
import unittest
from urllib.error import HTTPError

from smart_news.platforms import (
    BloggerReadOnlyClient,
    FacebookPagesReadOnlyClient,
    PlatformAPIError,
    require_live_publish_approval,
)


class FakeResponse:
    def __init__(self, payload, status=200):
        self.payload = json.dumps(payload).encode("utf-8")
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size=-1):
        return self.payload if size < 0 else self.payload[:size]


class PlatformConnectionTests(unittest.TestCase):
    def test_blogger_lists_blog_metadata_without_write_methods(self):
        def opener(request, timeout):
            self.assertIn("/users/self/blogs", request.full_url)
            self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
            return FakeResponse({"items": [{
                "id": "123", "name": "Global Markets",
                "url": "https://example.blogspot.com",
            }]})
        blogs = BloggerReadOnlyClient("test-token", opener).list_blogs()
        self.assertEqual(blogs[0].blog_id, "123")
        self.assertEqual(blogs[0].name, "Global Markets")
        self.assertFalse(hasattr(BloggerReadOnlyClient, "publish_post"))

    def test_blogger_posts_validate_blog_id_and_page_size(self):
        requested = []
        def opener(request, timeout):
            requested.append(request.full_url)
            return FakeResponse({"items": [], "nextPageToken": "next"})
        client = BloggerReadOnlyClient("test-token", opener)
        result = client.list_posts("123", max_results=20, page_token="cursor")
        self.assertEqual(result["nextPageToken"], "next")
        self.assertIn("pageToken=cursor", requested[0])
        with self.assertRaises(ValueError):
            client.list_posts("123/../../other")
        with self.assertRaises(ValueError):
            client.list_posts("123", max_results=True)

    def test_facebook_lists_page_ids_names_and_tasks_only(self):
        def opener(request, timeout):
            self.assertIn("/me/accounts", request.full_url)
            self.assertNotIn("access_token", request.full_url)
            return FakeResponse({"data": [{
                "id": "456", "name": "SMART Global",
                "tasks": ["CREATE_CONTENT", "ANALYZE"],
            }]})
        pages = FacebookPagesReadOnlyClient("user-token", opener).list_pages()
        self.assertEqual(pages[0].page_id, "456")
        self.assertEqual(pages[0].tasks, ("CREATE_CONTENT", "ANALYZE"))
        self.assertFalse(hasattr(pages[0], "access_token"))

    def test_invalid_meta_tasks_are_rejected(self):
        client = FacebookPagesReadOnlyClient(
            "user-token", lambda request, timeout: FakeResponse({"data": [{"id": "1", "tasks": "bad"}]})
        )
        with self.assertRaises(PlatformAPIError):
            client.list_pages()

    def test_empty_token_rejected_before_network(self):
        with self.assertRaises(ValueError):
            BloggerReadOnlyClient("")
        with self.assertRaises(ValueError):
            FacebookPagesReadOnlyClient("")

    def test_platform_errors_do_not_leak_response_body(self):
        def opener(request, timeout):
            raise HTTPError(request.full_url, 401, "unauthorized", None, None)
        with self.assertRaises(PlatformAPIError) as caught:
            BloggerReadOnlyClient("secret-token", opener).list_blogs()
        self.assertNotIn("secret-token", str(caught.exception))

    def test_publish_gate_fails_closed_by_default(self):
        with self.assertRaises(PermissionError):
            require_live_publish_approval()

    def test_publish_gate_requires_all_three_approvals(self):
        with self.assertRaises(PermissionError):
            require_live_publish_approval(owner_approved=True, editorial_reviewed=True)
        require_live_publish_approval(
            owner_approved=True, editorial_reviewed=True, live_publishing_enabled=True
        )


if __name__ == "__main__":
    unittest.main()
