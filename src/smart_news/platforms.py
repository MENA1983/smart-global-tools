"""Read-only clients for official Blogger and Meta Pages APIs."""
from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BLOGGER_API = "https://www.googleapis.com/blogger/v3"
META_GRAPH_API = "https://graph.facebook.com/v27.0"
MAX_RESPONSE_BYTES = 1_000_000
REQUEST_TIMEOUT_SECONDS = 15


class PlatformAPIError(RuntimeError):
    """Sanitized platform API error; never includes credentials or response bodies."""


def _get_json(url: str, access_token: str, opener: Callable[..., Any] = urlopen) -> dict:
    if not isinstance(access_token, str) or not access_token.strip():
        raise ValueError("An access token is required")
    if not url.startswith(("https://www.googleapis.com/", "https://graph.facebook.com/")):
        raise ValueError("Only approved platform API hosts are allowed")
    request = Request(url, headers={
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json",
        "User-Agent": "SMART-Newsroom/0.2",
    }, method="GET")
    try:
        with opener(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            if getattr(response, "status", 200) != 200:
                raise PlatformAPIError("Platform API returned an unexpected HTTP status")
            raw = response.read(MAX_RESPONSE_BYTES + 1)
            if len(raw) > MAX_RESPONSE_BYTES:
                raise PlatformAPIError("Platform API response exceeded the size limit")
            payload = json.loads(raw.decode("utf-8"))
    except HTTPError as exc:
        raise PlatformAPIError(f"Platform API returned HTTP {exc.code}") from None
    except URLError:
        raise PlatformAPIError("Platform API connection failed") from None
    except (UnicodeDecodeError, json.JSONDecodeError):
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
        if not isinstance(access_token, str) or not access_token.strip():
            raise ValueError("An access token is required")
        self._access_token, self._opener = access_token, opener

    def list_blogs(self) -> list[BloggerBlog]:
        payload = _get_json(f"{BLOGGER_API}/users/self/blogs", self._access_token, self._opener)
        items = payload.get("items", [])
        if not isinstance(items, list):
            raise PlatformAPIError("Blogger returned an invalid blog list")
        return [
            BloggerBlog(str(item["id"]), str(item.get("name", "")), str(item.get("url", "")))
            for item in items if isinstance(item, dict) and item.get("id")
        ]

    def list_posts(self, blog_id: str, max_results: int = 10, page_token: str | None = None) -> dict:
        if not isinstance(blog_id, str) or not blog_id.isdigit():
            raise ValueError("blog_id must contain digits only")
        if not isinstance(max_results, int) or isinstance(max_results, bool) or not 1 <= max_results <= 50:
            raise ValueError("max_results must be an integer between 1 and 50")
        params = {"maxResults": max_results, "status": "LIVE"}
        if page_token is not None:
            if not isinstance(page_token, str) or not page_token.strip() or len(page_token) > 500:
                raise ValueError("page_token is invalid")
            params["pageToken"] = page_token
        query = urlencode(params)
        return _get_json(
            f"{BLOGGER_API}/blogs/{blog_id}/posts?{query}",
            self._access_token,
            self._opener,
        )


@dataclass(frozen=True)
class FacebookPage:
    page_id: str
    name: str
    tasks: tuple[str, ...]


class FacebookPagesReadOnlyClient:
    """Read-only Meta Pages discovery; requires pages_show_list."""

    def __init__(self, user_access_token: str, opener: Callable[..., Any] = urlopen):
        if not isinstance(user_access_token, str) or not user_access_token.strip():
            raise ValueError("A user access token is required")
        self._user_access_token, self._opener = user_access_token, opener

    def list_pages(self) -> list[FacebookPage]:
        query = urlencode({"fields": "id,name,tasks"})
        payload = _get_json(
            f"{META_GRAPH_API}/me/accounts?{query}",
            self._user_access_token,
            self._opener,
        )
        items = payload.get("data", [])
        if not isinstance(items, list):
            raise PlatformAPIError("Meta returned an invalid Page list")
        pages = []
        for item in items:
            if not isinstance(item, dict) or not item.get("id"):
                continue
            tasks = item.get("tasks", [])
            if not isinstance(tasks, list):
                raise PlatformAPIError("Meta returned invalid Page tasks")
            pages.append(FacebookPage(
                str(item["id"]),
                str(item.get("name", "")),
                tuple(str(task) for task in tasks if isinstance(task, str)),
            ))
        return pages


def require_live_publish_approval(
    *,
    owner_approved: bool = False,
    editorial_reviewed: bool = False,
    live_publishing_enabled: bool = False,
) -> None:
    """Fail closed unless all independent publication gates are true."""
    if not (owner_approved and editorial_reviewed and live_publishing_enabled):
        raise PermissionError(
            "Live publishing is disabled: owner approval, editorial review, "
            "and an explicit runtime enable flag are all required."
        )
