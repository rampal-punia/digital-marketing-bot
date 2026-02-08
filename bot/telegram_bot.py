"""Telegram Bot interface for Digital Marketing Bot.

A conversational Telegram bot that lets you:
- Post to LinkedIn, Facebook, Reddit
- Comment on LinkedIn posts
- Discover trending content
- Generate content ideas
- Manage scheduled posts

Commands:
  /start - Welcome + status
  /status - Check platform connections
  /post - Post to a platform
  /linkedin - LinkedIn operations
  /reddit - Reddit operations
  /facebook - Facebook operations
  /trending - Find trending content
  /generate - Generate content ideas
  /help - Show all commands
"""

import logging
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    ConversationHandler,
    filters,
)

from config import Config
from utils.helpers import setup_logging, format_post_preview, format_result, truncate

logger = logging.getLogger(__name__)

# Conversation states
CHOOSING_PLATFORM, ENTERING_CONTENT, CHOOSING_SUBREDDIT, ENTERING_TITLE = range(4)

# Platform clients (lazy-loaded)
_linkedin = None
_reddit = None
_facebook = None
_scraper = None
_generator = None


def _get_linkedin():
    global _linkedin
    if _linkedin is None:
        from platforms.linkedin import create_client

        _linkedin = create_client()
    return _linkedin


def _get_reddit():
    global _reddit
    if _reddit is None:
        from platforms.reddit import create_client

        _reddit = create_client()
    return _reddit


def _get_facebook():
    global _facebook
    if _facebook is None:
        from platforms.facebook import create_client

        _facebook = create_client()
    return _facebook


def _get_scraper():
    global _scraper
    if _scraper is None:
        from content.scraper import ContentScraper

        _scraper = ContentScraper()
    return _scraper


def _get_generator():
    global _generator
    if _generator is None:
        from content.generator import ContentGenerator

        _generator = ContentGenerator()
    return _generator


def is_authorized(user_id: int) -> bool:
    """Check if a Telegram user is authorized."""
    if not Config.ALLOWED_TELEGRAM_USERS:
        return True  # No restriction if not configured
    return user_id in Config.ALLOWED_TELEGRAM_USERS


# ── Command Handlers ──


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Welcome message and status check."""
    if not is_authorized(update.effective_user.id):
        await update.message.reply_text("⛔ Unauthorized. Contact the admin.")
        return

    status = Config.summary()
    await update.message.reply_text(
        f"🚀 <b>Digital Marketing Bot</b>\n"
        f"<i>by Aparsoft Private Limited</i>\n\n"
        f"{status}\n\n"
        f"Use /help to see all commands.",
        parse_mode="HTML",
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show all available commands."""
    if not is_authorized(update.effective_user.id):
        return

    await update.message.reply_text(
        "📋 <b>Available Commands</b>\n\n"
        "📝 <b>Posting</b>\n"
        "/post — Post to any platform (interactive)\n"
        "/linkedin_post &lt;text&gt; — Quick LinkedIn post\n"
        "/reddit_post &lt;subreddit&gt; | &lt;title&gt; | &lt;body&gt;\n"
        "/facebook_post &lt;text&gt; — Quick Facebook page post\n\n"
        "💬 <b>Engagement</b>\n"
        "/linkedin_comment &lt;post_urn&gt; | &lt;comment&gt;\n"
        "/reddit_comment &lt;post_id&gt; | &lt;comment&gt;\n\n"
        "🔍 <b>Discovery</b>\n"
        "/trending — Find trending content\n"
        "/reddit_hot &lt;subreddit&gt; — Hot posts from a sub\n"
        "/reddit_top &lt;subreddit&gt; — Top weekly posts\n\n"
        "✨ <b>Content</b>\n"
        "/generate &lt;topic&gt; — Generate content brief\n"
        "/rewrite &lt;platform&gt; | &lt;text&gt; — Adapt for platform\n\n"
        "⚙️ <b>System</b>\n"
        "/status — Platform connection status\n"
        "/help — This message\n",
        parse_mode="HTML",
    )


async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show platform connection status."""
    if not is_authorized(update.effective_user.id):
        return

    status = Config.summary()
    await update.message.reply_text(f"⚙️ <b>Status</b>\n\n{status}", parse_mode="HTML")


# ── LinkedIn Commands ──


async def linkedin_post_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Quick LinkedIn post: /linkedin_post <text>"""
    if not is_authorized(update.effective_user.id):
        return

    text = " ".join(context.args) if context.args else ""
    if not text:
        await update.message.reply_text(
            "Usage: /linkedin_post Your post text here\n\n"
            "Or just send me text and I'll ask which platform."
        )
        return

    await update.message.reply_text("📤 Posting to LinkedIn...")
    try:
        client = _get_linkedin()
        result = client.create_post(text)
        await update.message.reply_text(format_result(result))
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


async def linkedin_org_post_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Post as Aparsoft on LinkedIn: /aparsoft_post <text>"""
    if not is_authorized(update.effective_user.id):
        return

    text = " ".join(context.args) if context.args else ""
    if not text:
        await update.message.reply_text("Usage: /aparsoft_post Your post text here")
        return

    await update.message.reply_text("📤 Posting as Aparsoft on LinkedIn...")
    try:
        client = _get_linkedin()
        result = client.create_org_post(text)
        await update.message.reply_text(format_result(result))
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


async def linkedin_comment_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comment on LinkedIn: /linkedin_comment <post_urn> | <comment>"""
    if not is_authorized(update.effective_user.id):
        return

    text = " ".join(context.args) if context.args else ""
    if "|" not in text:
        await update.message.reply_text(
            "Usage: /linkedin_comment urn:li:activity:123 | Your comment"
        )
        return

    parts = text.split("|", 1)
    post_urn = parts[0].strip()
    comment = parts[1].strip()

    await update.message.reply_text("💬 Commenting on LinkedIn...")
    try:
        client = _get_linkedin()
        result = client.comment_on_post(post_urn, comment)
        await update.message.reply_text(format_result(result))
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


# ── Reddit Commands ──


async def reddit_post_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reddit post: /reddit_post <subreddit> | <title> | <body>"""
    if not is_authorized(update.effective_user.id):
        return

    text = " ".join(context.args) if context.args else ""
    parts = text.split("|")
    if len(parts) < 2:
        await update.message.reply_text(
            "Usage: /reddit_post subreddit | Title | Body text (optional)"
        )
        return

    subreddit = parts[0].strip()
    title = parts[1].strip()
    body = parts[2].strip() if len(parts) > 2 else ""

    await update.message.reply_text(f"📤 Posting to r/{subreddit}...")
    try:
        client = _get_reddit()
        result = client.create_text_post(subreddit, title, body)
        await update.message.reply_text(format_result(result))
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


async def reddit_comment_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comment on Reddit: /reddit_comment <post_id> | <comment>"""
    if not is_authorized(update.effective_user.id):
        return

    text = " ".join(context.args) if context.args else ""
    if "|" not in text:
        await update.message.reply_text(
            "Usage: /reddit_comment abc123 | Your comment text"
        )
        return

    parts = text.split("|", 1)
    post_id = parts[0].strip()
    comment = parts[1].strip()

    await update.message.reply_text("💬 Commenting on Reddit...")
    try:
        client = _get_reddit()
        result = client.comment_on_post(post_id, comment)
        await update.message.reply_text(format_result(result))
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


async def reddit_hot_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Hot posts: /reddit_hot <subreddit>"""
    if not is_authorized(update.effective_user.id):
        return

    sub = context.args[0] if context.args else "technology"

    await update.message.reply_text(f"🔍 Fetching hot posts from r/{sub}...")
    try:
        client = _get_reddit()
        posts = client.get_hot_posts(sub, limit=5)
        if not posts:
            await update.message.reply_text("No posts found.")
            return

        for post in posts[:5]:
            preview = format_post_preview({**post, "platform": "reddit"})
            await update.message.reply_text(preview)
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


async def reddit_top_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Top posts: /reddit_top <subreddit>"""
    if not is_authorized(update.effective_user.id):
        return

    sub = context.args[0] if context.args else "technology"

    await update.message.reply_text(f"🔍 Fetching top posts from r/{sub}...")
    try:
        client = _get_reddit()
        posts = client.get_top_posts(sub, time_filter="week", limit=5)
        if not posts:
            await update.message.reply_text("No posts found.")
            return

        for post in posts[:5]:
            preview = format_post_preview({**post, "platform": "reddit"})
            await update.message.reply_text(preview)
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


# ── Facebook Commands ──


async def facebook_post_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Facebook page post: /facebook_post <text>"""
    if not is_authorized(update.effective_user.id):
        return

    text = " ".join(context.args) if context.args else ""
    if not text:
        await update.message.reply_text("Usage: /facebook_post Your post text here")
        return

    await update.message.reply_text("📤 Posting to Facebook Page...")
    try:
        client = _get_facebook()
        result = client.create_post(text)
        await update.message.reply_text(format_result(result))
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


# ── Content & Discovery Commands ──


async def trending_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Find trending content across platforms."""
    if not is_authorized(update.effective_user.id):
        return

    topics = list(context.args) if context.args else ["technology", "AI", "startup"]
    subs = ["technology", "marketing", "entrepreneur", "startups"]

    await update.message.reply_text("🔍 Scanning for trending content...")
    try:
        scraper = _get_scraper()
        content = scraper.discover_content(topics, subs, limit=5)
        if not content:
            await update.message.reply_text("No trending content found.")
            return

        await update.message.reply_text(
            f"📊 <b>Top {len(content[:5])} Trending Posts</b>\n", parse_mode="HTML"
        )
        for item in content[:5]:
            preview = format_post_preview(item)
            await update.message.reply_text(preview)
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


async def generate_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Generate a content brief: /generate <topic>"""
    if not is_authorized(update.effective_user.id):
        return

    topic = " ".join(context.args) if context.args else ""
    if not topic:
        await update.message.reply_text("Usage: /generate AI trends in 2025")
        return

    gen = _get_generator()

    # Generate briefs for all platforms
    for platform in ["linkedin", "reddit", "facebook"]:
        brief = gen.create_content_brief(topic, platform)
        await update.message.reply_text(
            f"✨ <b>{platform.upper()} Brief</b>\n\n"
            f"<pre>{truncate(brief, 1500)}</pre>",
            parse_mode="HTML",
        )


async def rewrite_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Rewrite content for a platform: /rewrite <platform> | <text>"""
    if not is_authorized(update.effective_user.id):
        return

    text = " ".join(context.args) if context.args else ""
    if "|" not in text:
        await update.message.reply_text(
            "Usage: /rewrite linkedin | Your content here..."
        )
        return

    parts = text.split("|", 1)
    platform = parts[0].strip().lower()
    content = parts[1].strip()

    gen = _get_generator()
    rewritten = gen.rewrite_for_platform(content, platform)
    await update.message.reply_text(
        f"✏️ <b>Rewritten for {platform.upper()}</b>\n\n{rewritten}",
        parse_mode="HTML",
    )


# ── Interactive Post Flow ──


async def post_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Interactive posting flow."""
    if not is_authorized(update.effective_user.id):
        return

    keyboard = [
        [
            InlineKeyboardButton("LinkedIn (Personal)", callback_data="post_linkedin"),
            InlineKeyboardButton("LinkedIn (Aparsoft)", callback_data="post_aparsoft"),
        ],
        [
            InlineKeyboardButton("Reddit", callback_data="post_reddit"),
            InlineKeyboardButton("Facebook", callback_data="post_facebook"),
        ],
        [InlineKeyboardButton("All Platforms", callback_data="post_all")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "📝 <b>Where do you want to post?</b>",
        reply_markup=reply_markup,
        parse_mode="HTML",
    )
    return CHOOSING_PLATFORM


async def platform_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle platform selection callback."""
    query = update.callback_query
    await query.answer()

    choice = query.data
    context.user_data["post_platform"] = choice

    if choice == "post_reddit":
        await query.edit_message_text(
            "📝 Enter subreddit, title, and body separated by |:\n\n"
            "Example: technology | AI Revolution | Body text here..."
        )
        return CHOOSING_SUBREDDIT
    else:
        platform_name = {
            "post_linkedin": "LinkedIn (Personal)",
            "post_aparsoft": "LinkedIn (Aparsoft)",
            "post_facebook": "Facebook Page",
            "post_all": "All Platforms",
        }.get(choice, choice)

        await query.edit_message_text(
            f"📝 Send me the content to post on <b>{platform_name}</b>:",
            parse_mode="HTML",
        )
        return ENTERING_CONTENT


async def receive_content(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive and publish content."""
    text = update.message.text
    platform = context.user_data.get("post_platform", "")

    results = []

    if platform in ("post_linkedin", "post_all"):
        await update.message.reply_text("📤 Posting to LinkedIn...")
        try:
            client = _get_linkedin()
            results.append(("LinkedIn", client.create_post(text)))
        except Exception as e:
            results.append(("LinkedIn", {"ok": False, "error": str(e)}))

    if platform in ("post_aparsoft", "post_all"):
        await update.message.reply_text("📤 Posting as Aparsoft...")
        try:
            client = _get_linkedin()
            results.append(("Aparsoft", client.create_org_post(text)))
        except Exception as e:
            results.append(("Aparsoft", {"ok": False, "error": str(e)}))

    if platform in ("post_facebook", "post_all"):
        await update.message.reply_text("📤 Posting to Facebook...")
        try:
            client = _get_facebook()
            results.append(("Facebook", client.create_post(text)))
        except Exception as e:
            results.append(("Facebook", {"ok": False, "error": str(e)}))

    # Send results
    for name, result in results:
        await update.message.reply_text(
            f"<b>{name}:</b> {format_result(result)}", parse_mode="HTML"
        )

    return ConversationHandler.END


async def receive_reddit_content(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive Reddit post content (subreddit | title | body)."""
    text = update.message.text
    parts = text.split("|")

    if len(parts) < 2:
        await update.message.reply_text("Please use format: subreddit | title | body")
        return CHOOSING_SUBREDDIT

    subreddit = parts[0].strip()
    title = parts[1].strip()
    body = parts[2].strip() if len(parts) > 2 else ""

    await update.message.reply_text(f"📤 Posting to r/{subreddit}...")
    try:
        client = _get_reddit()
        result = client.create_text_post(subreddit, title, body)
        await update.message.reply_text(format_result(result))
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

    return ConversationHandler.END


async def cancel_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancel current operation."""
    await update.message.reply_text("Cancelled.")
    return ConversationHandler.END


# ── Free-text Handler ──


async def handle_freetext(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle free-text messages with helpful hints."""
    if not is_authorized(update.effective_user.id):
        return

    text = update.message.text
    if len(text) > 50:
        # Long text — offer to post it
        keyboard = [
            [
                InlineKeyboardButton("LinkedIn", callback_data="quick_linkedin"),
                InlineKeyboardButton("Facebook", callback_data="quick_facebook"),
            ],
            [
                InlineKeyboardButton(
                    "Aparsoft LinkedIn", callback_data="quick_aparsoft"
                ),
                InlineKeyboardButton("Ignore", callback_data="quick_ignore"),
            ],
        ]
        context.user_data["pending_text"] = text
        await update.message.reply_text(
            "📝 Looks like a post! Where would you like to share it?",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
    else:
        await update.message.reply_text(
            "Use /help to see available commands, or send me a longer text to post."
        )


async def quick_post_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle quick-post inline button callbacks."""
    query = update.callback_query
    await query.answer()

    choice = query.data
    text = context.user_data.get("pending_text", "")

    if choice == "quick_ignore" or not text:
        await query.edit_message_text("👍 Got it, no post.")
        return

    if choice == "quick_linkedin":
        await query.edit_message_text("📤 Posting to LinkedIn...")
        try:
            client = _get_linkedin()
            result = client.create_post(text)
            await query.message.reply_text(format_result(result))
        except Exception as e:
            await query.message.reply_text(f"❌ Error: {e}")

    elif choice == "quick_aparsoft":
        await query.edit_message_text("📤 Posting as Aparsoft...")
        try:
            client = _get_linkedin()
            result = client.create_org_post(text)
            await query.message.reply_text(format_result(result))
        except Exception as e:
            await query.message.reply_text(f"❌ Error: {e}")

    elif choice == "quick_facebook":
        await query.edit_message_text("📤 Posting to Facebook...")
        try:
            client = _get_facebook()
            result = client.create_post(text)
            await query.message.reply_text(format_result(result))
        except Exception as e:
            await query.message.reply_text(f"❌ Error: {e}")


# ── Main ──


def create_app() -> Application:
    """Build and configure the Telegram bot application."""
    if not Config.TELEGRAM_BOT_TOKEN:
        raise ValueError(
            "TELEGRAM_BOT_TOKEN not set. Get one from @BotFather on Telegram."
        )

    app = Application.builder().token(Config.TELEGRAM_BOT_TOKEN).build()

    # Interactive post conversation
    post_conv = ConversationHandler(
        entry_points=[CommandHandler("post", post_cmd)],
        states={
            CHOOSING_PLATFORM: [CallbackQueryHandler(platform_choice)],
            ENTERING_CONTENT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_content)
            ],
            CHOOSING_SUBREDDIT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_reddit_content)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_cmd)],
    )

    # Register handlers
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("status", status_cmd))

    # LinkedIn
    app.add_handler(CommandHandler("linkedin_post", linkedin_post_cmd))
    app.add_handler(CommandHandler("aparsoft_post", linkedin_org_post_cmd))
    app.add_handler(CommandHandler("linkedin_comment", linkedin_comment_cmd))

    # Reddit
    app.add_handler(CommandHandler("reddit_post", reddit_post_cmd))
    app.add_handler(CommandHandler("reddit_comment", reddit_comment_cmd))
    app.add_handler(CommandHandler("reddit_hot", reddit_hot_cmd))
    app.add_handler(CommandHandler("reddit_top", reddit_top_cmd))

    # Facebook
    app.add_handler(CommandHandler("facebook_post", facebook_post_cmd))

    # Content
    app.add_handler(CommandHandler("trending", trending_cmd))
    app.add_handler(CommandHandler("generate", generate_cmd))
    app.add_handler(CommandHandler("rewrite", rewrite_cmd))

    # Interactive flows
    app.add_handler(post_conv)

    # Quick-post callbacks
    app.add_handler(CallbackQueryHandler(quick_post_callback, pattern="^quick_"))

    # Free-text handler (must be last)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_freetext))

    return app


def run():
    """Start the Telegram bot."""
    setup_logging(Config.LOG_LEVEL)
    logger.info("Starting Digital Marketing Bot...")

    app = create_app()
    logger.info("Bot is running. Press Ctrl+C to stop.")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    run()
