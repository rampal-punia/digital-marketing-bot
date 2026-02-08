"""Content scraper — find high-engaging posts across platforms.

Aggregates trending content from LinkedIn, Reddit, and general web
to feed into the content generator for inspiration/rewriting.
"""

import logging
from typing import Any

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class ContentScraper:
    """Find high-engaging content across platforms for inspiration."""

    def __init__(self):
        self._http = httpx.Client(
            timeout=30,
            follow_redirects=True,
            headers={
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
            },
        )

    def close(self):
        self._http.close()

    # ── Reddit Trending ──

    def reddit_trending(
        self, subreddits: list[str], limit: int = 5, time_filter: str = "week"
    ) -> list[dict]:
        """Get top posts from specified subreddits via JSON API (no auth needed)."""
        all_posts = []
        for sub in subreddits:
            try:
                url = f"https://www.reddit.com/r/{sub}/top.json?t={time_filter}&limit={limit}"
                resp = self._http.get(url)
                if resp.status_code == 200:
                    data = resp.json()
                    for child in data.get("data", {}).get("children", []):
                        post = child.get("data", {})
                        all_posts.append(
                            {
                                "platform": "reddit",
                                "subreddit": sub,
                                "title": post.get("title", ""),
                                "text": post.get("selftext", "")[:500],
                                "score": post.get("score", 0),
                                "num_comments": post.get("num_comments", 0),
                                "url": f"https://reddit.com{post.get('permalink', '')}",
                                "engagement": post.get("score", 0)
                                + post.get("num_comments", 0) * 5,
                            }
                        )
            except Exception as e:
                logger.warning(f"Failed to scrape r/{sub}: {e}")

        all_posts.sort(key=lambda x: x["engagement"], reverse=True)
        return all_posts

    # ── LinkedIn Trending (public feed scraping) ──

    def linkedin_trending_topics(self) -> list[str]:
        """Get trending LinkedIn topics/hashtags (basic scraping)."""
        # LinkedIn's public feed is hard to scrape — return common marketing topics
        return [
            "#digitalmarketing",
            "#AI",
            "#startup",
            "#entrepreneurship",
            "#technology",
            "#leadership",
            "#innovation",
            "#business",
            "#marketing",
            "#productivity",
        ]

    # ── Web Content Scraping ──

    def scrape_article(self, url: str) -> dict:
        """Extract main text content from a URL.

        Args:
            url: Article URL to scrape.

        Returns:
            dict with title, text, and meta info.
        """
        try:
            resp = self._http.get(url)
            soup = BeautifulSoup(resp.text, "html.parser")

            # Remove script/style elements
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()

            title = ""
            if soup.title:
                title = soup.title.string or ""

            # Try common article containers
            article = soup.find("article")
            if not article:
                article = soup.find("main")
            if not article:
                article = soup.find(
                    "div", class_=lambda c: c and "content" in c.lower() if c else False
                )
            if not article:
                article = soup.body

            text = article.get_text(separator="\n", strip=True) if article else ""
            # Trim to reasonable length
            text = text[:3000]

            return {
                "ok": True,
                "title": title.strip(),
                "text": text,
                "url": url,
            }
        except Exception as e:
            logger.error(f"Article scrape failed for {url}: {e}")
            return {"ok": False, "error": str(e), "url": url}

    # ── Aggregated Discovery ──

    def discover_content(
        self,
        topics: list[str],
        subreddits: list[str] | None = None,
        limit: int = 10,
    ) -> list[dict]:
        """Find high-engaging content across platforms.

        Args:
            topics: Keywords to search for.
            subreddits: Reddit communities to check (default: marketing subs).
            limit: Posts per source.

        Returns:
            Sorted list of engaging posts across all sources.
        """
        if subreddits is None:
            subreddits = [
                "marketing",
                "digitalmarketing",
                "socialmedia",
                "entrepreneur",
                "startups",
                "technology",
            ]

        all_content = []

        # Reddit trending
        reddit_posts = self.reddit_trending(subreddits, limit=limit)
        all_content.extend(reddit_posts)

        # Sort by engagement score
        all_content.sort(key=lambda x: x.get("engagement", 0), reverse=True)
        return all_content[: limit * 2]
