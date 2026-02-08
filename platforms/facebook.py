"""Facebook Page integration — posting and content management.

Uses the Facebook Graph API with a Page Access Token.
"""

import logging

import requests

logger = logging.getLogger(__name__)

GRAPH_API_VERSION = "v24.0"
GRAPH_API_BASE = f"https://graph.facebook.com/{GRAPH_API_VERSION}"


class FacebookClient:
    """Facebook Page operations via Graph API."""

    def __init__(self, page_id: str, page_access_token: str):
        if not page_id or not page_access_token:
            raise ValueError(
                "Facebook Page ID and access token required. "
                "Set FACEBOOK_PAGE_ID and FACEBOOK_PAGE_ACCESS_TOKEN in .env"
            )
        self.page_id = page_id
        self.access_token = page_access_token
        logger.info(f"Facebook client initialized for page {page_id}")

    def _request(self, method: str, endpoint: str, **kwargs) -> dict:
        """Make a Graph API request."""
        url = f"{GRAPH_API_BASE}/{endpoint}"
        kwargs.setdefault("params", {})
        kwargs["params"]["access_token"] = self.access_token
        kwargs["timeout"] = 30

        resp = requests.request(method, url, **kwargs)
        data = resp.json()

        if "error" in data:
            logger.error(f"Facebook API error: {data['error']}")
            return {
                "ok": False,
                "error": data["error"].get("message", str(data["error"])),
            }

        return {"ok": True, **data}

    # ── Publishing ──

    def create_post(self, message: str, link: str = "") -> dict:
        """Publish a text/link post to the Page.

        Args:
            message: Post text content.
            link: Optional URL to share.

        Returns:
            dict with post ID or error.
        """
        data = {"message": message}
        if link:
            data["link"] = link

        try:
            result = self._request("POST", f"{self.page_id}/feed", data=data)
            if result.get("ok"):
                logger.info(f"Facebook post created: {result.get('id')}")
            return result
        except Exception as e:
            logger.error(f"Facebook post failed: {e}")
            return {"ok": False, "error": str(e)}

    def create_photo_post(self, photo_url: str, caption: str = "") -> dict:
        """Publish a photo post to the Page.

        Args:
            photo_url: URL of the photo.
            caption: Optional caption.
        """
        data = {"url": photo_url}
        if caption:
            data["message"] = caption  # Facebook uses 'message' for photo captions

        try:
            result = self._request("POST", f"{self.page_id}/photos", data=data)
            if result.get("ok"):
                logger.info(f"Facebook photo posted: {result.get('id')}")
            return result
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def schedule_post(self, message: str, publish_time: int, link: str = "") -> dict:
        """Schedule a post for future publishing.

        Args:
            message: Post text.
            publish_time: Unix timestamp (10 min to 30 days from now).
            link: Optional URL.
        """
        data = {
            "message": message,
            "published": "false",
            "scheduled_publish_time": str(publish_time),
        }
        if link:
            data["link"] = link

        try:
            return self._request("POST", f"{self.page_id}/feed", data=data)
        except Exception as e:
            return {"ok": False, "error": str(e)}

    # ── Reading ──

    def get_posts(self, limit: int = 10) -> list[dict]:
        """Get recent posts from the Page.

        Args:
            limit: Number of posts to retrieve.
        """
        try:
            result = self._request(
                "GET",
                f"{self.page_id}/feed",
                params={
                    "limit": limit,
                    "fields": "id,message,created_time,shares,likes.summary(true),comments.summary(true)",
                },
            )
            if result.get("ok") and "data" in result:
                posts = []
                for post in result["data"]:
                    posts.append(
                        {
                            "id": post.get("id"),
                            "message": post.get("message", ""),
                            "created_time": post.get("created_time"),
                            "likes": post.get("likes", {})
                            .get("summary", {})
                            .get("total_count", 0),
                            "comments": post.get("comments", {})
                            .get("summary", {})
                            .get("total_count", 0),
                            "shares": post.get("shares", {}).get("count", 0),
                        }
                    )
                return posts
            return []
        except Exception as e:
            logger.error(f"Facebook get posts failed: {e}")
            return []

    def get_post_insights(self, post_id: str) -> dict:
        """Get engagement insights for a specific post."""
        try:
            result = self._request(
                "GET",
                f"{post_id}",
                params={
                    "fields": "message,created_time,shares,likes.summary(true),comments.summary(true),reactions.summary(true)"
                },
            )
            return result
        except Exception as e:
            return {"ok": False, "error": str(e)}

    # ── Updating/Deleting ──

    def update_post(self, post_id: str, message: str) -> dict:
        """Update an existing post's message."""
        try:
            return self._request("POST", post_id, data={"message": message})
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def delete_post(self, post_id: str) -> dict:
        """Delete a post."""
        try:
            return self._request("DELETE", post_id)
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def get_page_info(self) -> dict:
        """Get basic page info."""
        try:
            return self._request(
                "GET",
                self.page_id,
                params={"fields": "name,fan_count,followers_count,about"},
            )
        except Exception as e:
            return {"ok": False, "error": str(e)}


def create_client() -> FacebookClient:
    """Factory: create a FacebookClient from env config."""
    from config import Config

    return FacebookClient(
        page_id=Config.FACEBOOK_PAGE_ID,
        page_access_token=Config.FACEBOOK_PAGE_ACCESS_TOKEN,
    )
