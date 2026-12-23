"""Read-only clients for official Blogger and Meta Page APIs."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BLOGGER_API = "https://www.googleapis.com/blogger/v3"
META_GRAPH_API = "https://graph.facebook.com/v27.0"

class PlatformAPIError(RuntimeError):
    """Sanitized platform API error; never includes credentials or response bodies."""

def _get_json(url: str, access_token: str, opener: Callable[..., Any] = urlopen) -> dict:
    if not access_token or not access_token.strip():
        raise ValueError("An access token is required")
    request = Request(url, headers={
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json",
        "User-Agent": "SMART-Newsroom/0.1",
    }, method="GET")
    try:
        with opener(request, timeout=15) as response:
            import json
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise PlatformAPIError(f"Platform API returned HTTP {exc.code}") from None
    except URLError:
        raise PlatformAPIError("Platform API connection failed") from None
    except (UnicodeDecodeError, ValueError):
        raise PlatformAPIError("Platform API returned an invalid response") from None
    if not isinstance(payload, dict):
        raise PlatformAPIError("Platform API returned an unexpected response")
    if "error" in payload:
        error = payload["error"]
        code = error.get("code") if isinstance(error, dict) else None
        raise PlatformAPIError(f"Platform API rejected the request (code: {code or 'unknown'})")
    return payload

@dataclass(frozen=True)
class BloggerBlog:
    blog_id: str
    name: str
    url: str

class BloggerReadOnlyClient:
    """Read-only Blogger client; requires the blogger.readonly OAuth scope."""
    def __init__(self, access_token: str, opener: Callable[..., Any] = urlopen):
        self._access_token, self._opener = access_token, opener

    def list_blogs(self) -> list[BloggerBlog]:
        payload = _get_json(f"{BLOGGER_API}/users/self/blogs", self._access_token, self._opener)
        items = payload.get("items", [])
        if not isinstance(items, list):
            raise PlatformAPIError("Blogger returned an invalid blog list")
        return [BloggerBlog(str(item.get("id", "")), str(item.get("name", "")), str(item.get("url", "")))
                for item in items if isinstance(item, dict) and item.get("id")]

    def list_posts(self, blog_id: str, max_results: int = 10) -> dict:
        if not blog_id or not blog_id.strip():
            raise ValueError("blog_id is required")
        if not 1 <= max_results <= 50:
            raise ValueError("max_results must be between 1 and 50")
        query = urlencode({"maxResults": max_results, "status": "LIVE"})
        return _get_json(f"{BLOGGER_API}/blogs/{blog_id}/posts?{query}", self._access_token, self._opener)

@dataclass(frozen=True)
class FacebookPage:
    page_id: str
    name: str
    tasks: tuple[str, ...]

class FacebookPagesReadOnlyClient:
    """Read-only Meta Pages discovery; requires pages_show_list."""
    def __init__(self, user_access_token: str, opener: Callable[..., Any] = urlopen):
        self._user_access_token, self._opener = user_access_token, opener

    def list_pages(self) -> list[FacebookPage]:
        query = urlencode({"fields": "id,name,tasks"})
        payload = _get_json(f"{META_GRAPH_API}/me/accounts?{query}", self._user_access_token, self._opener)
        items = payload.get("data", [])
        if not isinstance(items, list):
            raise PlatformAPIError("Meta returned an invalid Page list")
        return [FacebookPage(str(item["id"]), str(item.get("name", "")),
                             tuple(str(task) for task in item.get("tasks", []) if isinstance(task, str)))
                for item in items if isinstance(item, dict) and item.get("id")]

def require_live_publish_approval(*, owner_approved: bool = False,
                                  editorial_reviewed: bool = False,
                                  live_publishing_enabled: bool = False) -> None:
    """Fail closed unless all independent publication gates are true."""
    if not (owner_approved and editorial_reviewed and live_publishing_enabled):
        raise PermissionError("Live publishing is disabled: owner approval, editorial review, and an explicit runtime enable flag are all required.")
