"""Reddit integration — posting, commenting, and content discovery.

Uses PRAW (Python Reddit API Wrapper) for all operations.
"""

import logging

import praw

logger = logging.getLogger(__name__)


class RedditClient:
    """Reddit operations for posting and content discovery."""

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        username: str,
        password: str,
        user_agent: str = "DigitalMarketingBot/1.0",
    ):
        self.reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            username=username,
            password=password,
            user_agent=user_agent,
        )
        logger.info(f"Reddit authenticated as u/{username}")

    # ── Posting ──

    def create_text_post(self, subreddit: str, title: str, body: str = "") -> dict:
        """Create a text post (self-post) in a subreddit.

        Args:
            subreddit: Subreddit name (without r/).
            title: Post title.
            body: Post body text (markdown supported).

        Returns:
            dict with post URL or error.
        """
        try:
            sub = self.reddit.subreddit(subreddit)
            submission = sub.submit(title=title, selftext=body)
            logger.info(f"Reddit post created: {submission.url}")
            return {
                "ok": True,
                "url": submission.url,
                "id": submission.id,
                "title": submission.title,
            }
        except Exception as e:
            logger.error(f"Reddit post failed: {e}")
            return {"ok": False, "error": str(e)}

    def create_link_post(self, subreddit: str, title: str, url: str) -> dict:
        """Create a link post in a subreddit.

        Args:
            subreddit: Subreddit name.
            title: Post title.
            url: URL to share.

        Returns:
            dict with post details.
        """
        try:
            sub = self.reddit.subreddit(subreddit)
            submission = sub.submit(title=title, url=url)
            logger.info(f"Reddit link post: {submission.url}")
            return {
                "ok": True,
                "url": submission.url,
                "id": submission.id,
            }
        except Exception as e:
            logger.error(f"Reddit link post failed: {e}")
            return {"ok": False, "error": str(e)}

    def comment_on_post(self, post_id: str, comment_text: str) -> dict:
        """Comment on a Reddit post.

        Args:
            post_id: Reddit submission ID.
            comment_text: Comment body (markdown).

        Returns:
            dict with comment details.
        """
        try:
            submission = self.reddit.submission(id=post_id)
            comment = submission.reply(comment_text)
            logger.info(f"Reddit comment posted on {post_id}")
            return {
                "ok": True,
                "comment_id": comment.id,
                "url": f"https://reddit.com{comment.permalink}",
            }
        except Exception as e:
            logger.error(f"Reddit comment failed: {e}")
            return {"ok": False, "error": str(e)}

    # ── Content Discovery ──

    def get_hot_posts(self, subreddit: str, limit: int = 10) -> list[dict]:
        """Get hot posts from a subreddit.

        Args:
            subreddit: Subreddit name.
            limit: Number of posts.

        Returns:
            List of post dicts with title, score, url, etc.
        """
        try:
            sub = self.reddit.subreddit(subreddit)
            posts = []
            for submission in sub.hot(limit=limit):
                posts.append(
                    {
                        "title": submission.title,
                        "score": submission.score,
                        "url": submission.url,
                        "permalink": f"https://reddit.com{submission.permalink}",
                        "id": submission.id,
                        "num_comments": submission.num_comments,
                        "selftext": (
                            submission.selftext[:500] if submission.selftext else ""
                        ),
                        "author": str(submission.author),
                    }
                )
            return posts
        except Exception as e:
            logger.error(f"Reddit hot posts failed: {e}")
            return []

    def get_top_posts(
        self, subreddit: str, time_filter: str = "week", limit: int = 10
    ) -> list[dict]:
        """Get top posts from a subreddit.

        Args:
            subreddit: Subreddit name.
            time_filter: hour, day, week, month, year, all.
            limit: Number of posts.
        """
        try:
            sub = self.reddit.subreddit(subreddit)
            posts = []
            for submission in sub.top(time_filter=time_filter, limit=limit):
                posts.append(
                    {
                        "title": submission.title,
                        "score": submission.score,
                        "url": submission.url,
                        "permalink": f"https://reddit.com{submission.permalink}",
                        "id": submission.id,
                        "num_comments": submission.num_comments,
                        "selftext": (
                            submission.selftext[:500] if submission.selftext else ""
                        ),
                    }
                )
            return posts
        except Exception as e:
            logger.error(f"Reddit top posts failed: {e}")
            return []

    def search_posts(
        self,
        query: str,
        subreddit: str = "all",
        limit: int = 10,
        sort: str = "relevance",
        time_filter: str = "month",
    ) -> list[dict]:
        """Search Reddit for posts matching a query.

        Args:
            query: Search keywords.
            subreddit: Subreddit to search (default: all).
            limit: Max results.
            sort: relevance, hot, top, new, comments.
            time_filter: hour, day, week, month, year, all.
        """
        try:
            sub = self.reddit.subreddit(subreddit)
            posts = []
            for submission in sub.search(
                query, sort=sort, time_filter=time_filter, limit=limit
            ):
                posts.append(
                    {
                        "title": submission.title,
                        "score": submission.score,
                        "url": submission.url,
                        "subreddit": str(submission.subreddit),
                        "id": submission.id,
                        "num_comments": submission.num_comments,
                        "selftext": (
                            submission.selftext[:500] if submission.selftext else ""
                        ),
                    }
                )
            return posts
        except Exception as e:
            logger.error(f"Reddit search failed: {e}")
            return []

    def get_user_info(self) -> dict:
        """Get info about the authenticated user."""
        try:
            me = self.reddit.user.me()
            return {
                "ok": True,
                "username": me.name,
                "karma": me.link_karma + me.comment_karma,
                "link_karma": me.link_karma,
                "comment_karma": me.comment_karma,
            }
        except Exception as e:
            return {"ok": False, "error": str(e)}


def create_client() -> RedditClient:
    """Factory: create a RedditClient from env config."""
    from config import Config

    if not Config.REDDIT_CLIENT_ID:
        raise ValueError("Reddit credentials not configured. See .env.example")

    return RedditClient(
        client_id=Config.REDDIT_CLIENT_ID,
        client_secret=Config.REDDIT_CLIENT_SECRET,
        username=Config.REDDIT_USERNAME,
        password=Config.REDDIT_PASSWORD,
        user_agent=Config.REDDIT_USER_AGENT,
    )
