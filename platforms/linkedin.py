"""LinkedIn integration — posting, commenting, and content reading.

Uses the unofficial linkedin-api for personal accounts.
For organization pages, uses the official LinkedIn Marketing API.
"""

import logging
from typing import Any

logger = logging.getLogger(__name__)


class LinkedInClient:
    """LinkedIn operations for personal profile and company pages."""

    def __init__(
        self,
        email: str = "",
        password: str = "",
        access_token: str = "",
        organization_id: str = "",
    ):
        self.email = email
        self.password = password
        self.access_token = access_token
        self.organization_id = organization_id
        self._api = None
        self._official_headers = None

    def _get_api(self):
        """Lazy-init the unofficial LinkedIn API client."""
        if self._api is None:
            if not self.email or not self.password:
                raise ValueError(
                    "LinkedIn email and password required. "
                    "Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD in .env"
                )
            from linkedin_api import Linkedin

            self._api = Linkedin(self.email, self.password)
            logger.info("LinkedIn unofficial API authenticated")
        return self._api

    def _get_official_headers(self) -> dict:
        """Headers for official LinkedIn Marketing API."""
        if not self.access_token:
            raise ValueError(
                "LinkedIn access token required for official API. "
                "Set LINKEDIN_ACCESS_TOKEN in .env"
            )
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0",
            "LinkedIn-Version": "202504",
        }

    # ── Personal Profile Posts (unofficial API) ──

    def create_post(self, text: str, visibility: str = "PUBLIC") -> dict:
        """Create a text post on the authenticated user's profile.

        Args:
            text: Post content (up to ~3000 chars for best engagement).
            visibility: PUBLIC or CONNECTIONS.

        Returns:
            dict with post details or error info.
        """
        try:
            api = self._get_api()
            # linkedin-api uses post_v2 for newer API
            result = api.create_post(text, visibility=visibility)
            logger.info("LinkedIn post created successfully")
            return {"ok": True, "result": str(result)}
        except Exception as e:
            logger.error(f"LinkedIn post failed: {e}")
            return {"ok": False, "error": str(e)}

    def comment_on_post(self, post_urn: str, comment_text: str) -> dict:
        """Comment on a LinkedIn post.

        Args:
            post_urn: The post URN (e.g., urn:li:activity:7654321).
            comment_text: Comment content.

        Returns:
            dict with result.
        """
        try:
            api = self._get_api()
            result = api.create_comment(post_urn, comment_text)
            logger.info(f"Commented on {post_urn}")
            return {"ok": True, "result": str(result)}
        except Exception as e:
            logger.error(f"LinkedIn comment failed: {e}")
            return {"ok": False, "error": str(e)}

    def get_profile(self, username: str = "") -> dict:
        """Get a LinkedIn profile."""
        try:
            api = self._get_api()
            if username:
                profile = api.get_profile(username)
            else:
                profile = api.get_user_profile()
            return {"ok": True, "profile": profile}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def search_posts(self, keywords: str, limit: int = 10) -> list[dict]:
        """Search for posts by keywords to find high-engaging content."""
        try:
            api = self._get_api()
            results = api.search_posts(keywords, limit=limit)
            posts = []
            for r in results:
                post_data = {
                    "text": r.get("commentary", {}).get("text", ""),
                    "urn": r.get("entityUrn", ""),
                    "num_likes": r.get("socialDetail", {})
                    .get("totalSocialActivityCounts", {})
                    .get("numLikes", 0),
                    "num_comments": r.get("socialDetail", {})
                    .get("totalSocialActivityCounts", {})
                    .get("numComments", 0),
                }
                posts.append(post_data)
            return posts
        except Exception as e:
            logger.error(f"LinkedIn search failed: {e}")
            return []

    def get_feed(self, limit: int = 10) -> list[dict]:
        """Get posts from the user's feed."""
        try:
            api = self._get_api()
            feed = api.get_feed_posts(limit=limit)
            posts = []
            for item in feed:
                post_data = {
                    "text": item.get("commentary", ""),
                    "urn": item.get("entityUrn", ""),
                    "author": item.get("actor", {})
                    .get("name", {})
                    .get("text", "Unknown"),
                }
                posts.append(post_data)
            return posts
        except Exception as e:
            logger.error(f"Feed fetch failed: {e}")
            return []

    # ── Organization Posts (official API) ──

    def create_org_post(self, text: str) -> dict:
        """Create a post on behalf of an organization (requires official API).

        Args:
            text: Post content.

        Returns:
            dict with post ID or error.
        """
        import requests

        if not self.organization_id:
            return {"ok": False, "error": "LINKEDIN_ORGANIZATION_ID not set"}

        try:
            headers = self._get_official_headers()
            payload = {
                "author": f"urn:li:organization:{self.organization_id}",
                "commentary": text,
                "visibility": "PUBLIC",
                "distribution": {
                    "feedDistribution": "MAIN_FEED",
                    "targetEntities": [],
                    "thirdPartyDistributionChannels": [],
                },
                "lifecycleState": "PUBLISHED",
                "isReshareDisabledByAuthor": False,
            }
            resp = requests.post(
                "https://api.linkedin.com/rest/posts",
                headers=headers,
                json=payload,
                timeout=30,
            )
            if resp.status_code == 201:
                post_id = resp.headers.get("x-restli-id", "")
                logger.info(f"Org post created: {post_id}")
                return {"ok": True, "post_id": post_id}
            else:
                return {
                    "ok": False,
                    "error": f"HTTP {resp.status_code}: {resp.text}",
                }
        except Exception as e:
            return {"ok": False, "error": str(e)}


def create_client() -> LinkedInClient:
    """Factory: create a LinkedInClient from env config."""
    from config import Config

    return LinkedInClient(
        email=Config.LINKEDIN_EMAIL,
        password=Config.LINKEDIN_PASSWORD,
        access_token=Config.LINKEDIN_ACCESS_TOKEN,
        organization_id=Config.LINKEDIN_ORGANIZATION_ID,
    )
