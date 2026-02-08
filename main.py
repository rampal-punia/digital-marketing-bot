#!/usr/bin/env python3
"""Digital Marketing Bot — CLI & main entry point.

Usage:
    python main.py bot          # Start Telegram bot
    python main.py status       # Check platform connections
    python main.py post         # Interactive posting
    python main.py trending     # Find trending content
"""

import sys
import os

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import click
from rich.console import Console
from rich.table import Table

from config import Config
from utils.helpers import setup_logging, format_result, format_post_preview

console = Console()


@click.group()
def cli():
    """🚀 Digital Marketing Bot — Post to LinkedIn, Reddit, Facebook from CLI or Telegram."""
    setup_logging(Config.LOG_LEVEL)


@cli.command()
def bot():
    """Start the Telegram bot."""
    from bot.telegram_bot import run

    run()


@cli.command()
def status():
    """Check platform connection status."""
    table = Table(title="Platform Status")
    table.add_column("Platform", style="cyan")
    table.add_column("Status", style="green")

    for platform, ok in Config.validate().items():
        status = "✅ Connected" if ok else "❌ Not configured"
        table.add_row(platform, status)

    console.print(table)


# ── LinkedIn CLI ──


@cli.group()
def linkedin():
    """LinkedIn operations."""
    pass


@linkedin.command("post")
@click.argument("text")
def linkedin_post(text: str):
    """Create a LinkedIn post."""
    from platforms.linkedin import create_client

    client = create_client()
    result = client.create_post(text)
    console.print(format_result(result))


@linkedin.command("org-post")
@click.argument("text")
def linkedin_org_post(text: str):
    """Create a post as Aparsoft on LinkedIn."""
    from platforms.linkedin import create_client

    client = create_client()
    result = client.create_org_post(text)
    console.print(format_result(result))


@linkedin.command("comment")
@click.argument("post_urn")
@click.argument("comment_text")
def linkedin_comment(post_urn: str, comment_text: str):
    """Comment on a LinkedIn post."""
    from platforms.linkedin import create_client

    client = create_client()
    result = client.comment_on_post(post_urn, comment_text)
    console.print(format_result(result))


@linkedin.command("search")
@click.argument("keywords")
@click.option("--limit", default=5, help="Number of results")
def linkedin_search(keywords: str, limit: int):
    """Search LinkedIn posts."""
    from platforms.linkedin import create_client

    client = create_client()
    posts = client.search_posts(keywords, limit=limit)
    for post in posts:
        console.print(format_post_preview(post))
        console.print("---")


# ── Reddit CLI ──


@cli.group()
def reddit():
    """Reddit operations."""
    pass


@reddit.command("post")
@click.argument("subreddit")
@click.argument("title")
@click.option("--body", default="", help="Post body text")
def reddit_post(subreddit: str, title: str, body: str):
    """Create a Reddit text post."""
    from platforms.reddit import create_client

    client = create_client()
    result = client.create_text_post(subreddit, title, body)
    console.print(format_result(result))


@reddit.command("link")
@click.argument("subreddit")
@click.argument("title")
@click.argument("url")
def reddit_link(subreddit: str, title: str, url: str):
    """Create a Reddit link post."""
    from platforms.reddit import create_client

    client = create_client()
    result = client.create_link_post(subreddit, title, url)
    console.print(format_result(result))


@reddit.command("comment")
@click.argument("post_id")
@click.argument("text")
def reddit_comment(post_id: str, text: str):
    """Comment on a Reddit post."""
    from platforms.reddit import create_client

    client = create_client()
    result = client.comment_on_post(post_id, text)
    console.print(format_result(result))


@reddit.command("hot")
@click.argument("subreddit")
@click.option("--limit", default=5, help="Number of posts")
def reddit_hot(subreddit: str, limit: int):
    """Get hot posts from a subreddit."""
    from platforms.reddit import create_client

    client = create_client()
    posts = client.get_hot_posts(subreddit, limit=limit)
    for post in posts:
        console.print(format_post_preview({**post, "platform": "reddit"}))
        console.print("---")


@reddit.command("top")
@click.argument("subreddit")
@click.option(
    "--time",
    "time_filter",
    default="week",
    help="Time filter: hour/day/week/month/year/all",
)
@click.option("--limit", default=5, help="Number of posts")
def reddit_top(subreddit: str, time_filter: str, limit: int):
    """Get top posts from a subreddit."""
    from platforms.reddit import create_client

    client = create_client()
    posts = client.get_top_posts(subreddit, time_filter=time_filter, limit=limit)
    for post in posts:
        console.print(format_post_preview({**post, "platform": "reddit"}))
        console.print("---")


# ── Facebook CLI ──


@cli.group()
def facebook():
    """Facebook Page operations."""
    pass


@facebook.command("post")
@click.argument("message")
@click.option("--link", default="", help="URL to share")
def facebook_post(message: str, link: str):
    """Create a Facebook page post."""
    from platforms.facebook import create_client

    client = create_client()
    result = client.create_post(message, link=link)
    console.print(format_result(result))


@facebook.command("posts")
@click.option("--limit", default=5, help="Number of posts")
def facebook_posts(limit: int):
    """List recent Facebook page posts."""
    from platforms.facebook import create_client

    client = create_client()
    posts = client.get_posts(limit=limit)
    for post in posts:
        console.print(format_post_preview({**post, "platform": "facebook"}))
        console.print("---")


# ── Content CLI ──


@cli.command()
@click.option(
    "--subs", default="technology,marketing,startup", help="Comma-separated subreddits"
)
@click.option("--limit", default=5, help="Posts per source")
def trending(subs: str, limit: int):
    """Find trending content across platforms."""
    from content.scraper import ContentScraper

    scraper = ContentScraper()
    subreddits = [s.strip() for s in subs.split(",")]
    content = scraper.discover_content([], subreddits, limit=limit)
    for item in content:
        console.print(format_post_preview(item))
        console.print("---")


@cli.command()
@click.argument("topic")
@click.option("--platform", default="linkedin", help="Target platform")
def generate(topic: str, platform: str):
    """Generate a content brief for a topic."""
    from content.generator import ContentGenerator

    gen = ContentGenerator()
    brief = gen.create_content_brief(topic, platform)
    console.print(brief)


if __name__ == "__main__":
    cli()
