"""Utility helpers for formatting and common operations."""

import json
import logging
from datetime import datetime


def setup_logging(level: str = "INFO") -> None:
    """Configure project-wide logging."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def truncate(text: str, max_len: int = 500) -> str:
    """Truncate text to max_len with ellipsis."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."


def format_post_preview(post: dict) -> str:
    """Format a post dict into a readable preview string."""
    lines = []
    if post.get("platform"):
        lines.append(f"📱 {post['platform'].upper()}")
    if post.get("title"):
        lines.append(f"📝 {post['title']}")
    if post.get("text") or post.get("message"):
        content = post.get("text") or post.get("message", "")
        lines.append(truncate(content, 200))
    if post.get("score"):
        lines.append(f"⬆️ Score: {post['score']}")
    if post.get("num_comments"):
        lines.append(f"💬 Comments: {post['num_comments']}")
    if post.get("url"):
        lines.append(f"🔗 {post['url']}")
    return "\n".join(lines)


def format_result(result: dict) -> str:
    """Format an API result dict into a user-friendly message."""
    if result.get("ok"):
        parts = ["✅ Success!"]
        if result.get("url"):
            parts.append(f"🔗 {result['url']}")
        if result.get("post_id"):
            parts.append(f"📝 Post ID: {result['post_id']}")
        if result.get("id"):
            parts.append(f"📝 ID: {result['id']}")
        return "\n".join(parts)
    else:
        return f"❌ Error: {result.get('error', 'Unknown error')}"


def now_iso() -> str:
    """Current time in ISO format."""
    return datetime.now().isoformat()
