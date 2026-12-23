import json
import unittest
from smart_news.platforms import BloggerReadOnlyClient, FacebookPagesReadOnlyClient, require_live_publish_approval

class FakeResponse:
    def __init__(self, payload): self.payload = json.dumps(payload).encode("utf-8")
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self): return self.payload

class PlatformConnectionTests(unittest.TestCase):
    def test_blogger_lists_blog_metadata(self):
        def opener(request, timeout):
            self.assertIn("/users/self/blogs", request.full_url)
            self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
            return FakeResponse({"items":[{"id":"123","name":"Global Markets","url":"https://example.blogspot.com"}]})
        blogs = BloggerReadOnlyClient("test-token", opener).list_blogs()
        self.assertEqual(blogs[0].blog_id, "123")
        self.assertEqual(blogs[0].name, "Global Markets")
        self.assertFalse(hasattr(BloggerReadOnlyClient, "publish_post"))

    def test_facebook_lists_page_ids_names_and_tasks(self):
        def opener(request, timeout):
            self.assertIn("/me/accounts", request.full_url)
            return FakeResponse({"data":[{"id":"456","name":"SMART Global","tasks":["CREATE_CONTENT","ANALYZE"]}]})
        pages = FacebookPagesReadOnlyClient("user-token", opener).list_pages()
        self.assertEqual(pages[0].page_id, "456")
        self.assertEqual(pages[0].tasks, ("CREATE_CONTENT","ANALYZE"))
        self.assertFalse(hasattr(pages[0], "access_token"))

    def test_empty_token_rejected_before_network(self):
        with self.assertRaises(ValueError): BloggerReadOnlyClient("").list_blogs()

    def test_publish_gate_fails_closed_by_default(self):
        with self.assertRaises(PermissionError): require_live_publish_approval()

    def test_publish_gate_requires_all_three_approvals(self):
        with self.assertRaises(PermissionError):
            require_live_publish_approval(owner_approved=True, editorial_reviewed=True)
        require_live_publish_approval(owner_approved=True, editorial_reviewed=True, live_publishing_enabled=True)

if __name__ == "__main__": unittest.main()
