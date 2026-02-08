"""Content generator — create and rewrite marketing content.

Uses templates and patterns to help create platform-specific content.
For LLM-based generation, this works alongside OpenClaw or any LLM API.
"""

import logging
import random
from datetime import datetime

logger = logging.getLogger(__name__)


# ── Post Templates ──

LINKEDIN_TEMPLATES = [
    "🔥 {hook}\n\n{body}\n\n{cta}\n\n{hashtags}",
    "💡 Here's something most people don't know about {topic}:\n\n{body}\n\n{cta}\n\n{hashtags}",
    "I've been thinking about {topic} lately.\n\n{body}\n\nWhat's your take? 👇\n\n{hashtags}",
    "3 things I learned about {topic} this week:\n\n1️⃣ {point1}\n2️⃣ {point2}\n3️⃣ {point3}\n\n{cta}\n\n{hashtags}",
    "The biggest mistake in {topic}?\n\n{body}\n\nHere's what works instead:\n\n{solution}\n\n{hashtags}",
]

REDDIT_TEMPLATES = [
    "{title}\n\n{body}\n\nWould love to hear your thoughts on this.",
    "{title}\n\n{body}\n\nHas anyone else experienced this?",
    "[Discussion] {title}\n\n{body}",
]

FACEBOOK_TEMPLATES = [
    "📢 {hook}\n\n{body}\n\n{cta}",
    "🚀 Exciting update from Aparsoft!\n\n{body}\n\n{cta}",
    "{body}\n\n💬 Let us know what you think in the comments!",
]

# ── Hashtag Collections ──

HASHTAG_SETS = {
    "tech": ["#technology", "#tech", "#innovation", "#digital", "#AI", "#software"],
    "marketing": [
        "#digitalmarketing",
        "#marketing",
        "#brandbuilding",
        "#growth",
        "#socialmedia",
    ],
    "startup": ["#startup", "#entrepreneurship", "#founder", "#business", "#scaling"],
    "ai": [
        "#AI",
        "#artificialintelligence",
        "#machinelearning",
        "#deeplearning",
        "#LLM",
    ],
    "development": ["#coding", "#programming", "#webdev", "#developer", "#software"],
    "aparsoft": ["#Aparsoft", "#AparCode", "#techcompany"],
}


class ContentGenerator:
    """Generate and transform content for social media platforms."""

    def __init__(self):
        pass

    def generate_hashtags(self, categories: list[str], count: int = 5) -> str:
        """Generate relevant hashtags from categories.

        Args:
            categories: List of category keys (tech, marketing, startup, etc.)
            count: Number of hashtags.
        """
        pool = []
        for cat in categories:
            pool.extend(HASHTAG_SETS.get(cat, []))
        if not pool:
            pool = HASHTAG_SETS.get("tech", []) + HASHTAG_SETS.get("marketing", [])

        selected = random.sample(pool, min(count, len(pool)))
        return " ".join(selected)

    def create_linkedin_post(
        self,
        topic: str,
        body: str,
        hook: str = "",
        cta: str = "Follow for more insights!",
        categories: list[str] | None = None,
        template_idx: int | None = None,
    ) -> str:
        """Create a LinkedIn post from components.

        Args:
            topic: Main topic/subject.
            body: Core content.
            hook: Opening hook line.
            cta: Call to action.
            categories: Hashtag categories.
            template_idx: Specific template index (random if None).
        """
        if categories is None:
            categories = ["tech", "marketing"]

        hashtags = self.generate_hashtags(categories)

        if template_idx is None:
            template_idx = random.randint(0, len(LINKEDIN_TEMPLATES) - 1)

        template = LINKEDIN_TEMPLATES[template_idx]

        return template.format(
            hook=hook or f"Here's a game-changer in {topic}",
            body=body,
            cta=cta,
            topic=topic,
            hashtags=hashtags,
            point1=body.split("\n")[0] if "\n" in body else body[:100],
            point2=body.split("\n")[1] if body.count("\n") > 0 else "...",
            point3=body.split("\n")[2] if body.count("\n") > 1 else "...",
            solution=body,
        )

    def create_reddit_post(
        self, title: str, body: str, template_idx: int | None = None
    ) -> dict:
        """Create a Reddit post from components.

        Returns:
            dict with 'title' and 'body' keys.
        """
        if template_idx is None:
            template_idx = random.randint(0, len(REDDIT_TEMPLATES) - 1)

        template = REDDIT_TEMPLATES[template_idx]
        formatted = template.format(title=title, body=body)

        # Split first line as title if it contains the title
        lines = formatted.split("\n", 1)
        return {
            "title": lines[0].strip(),
            "body": lines[1].strip() if len(lines) > 1 else "",
        }

    def create_facebook_post(
        self,
        body: str,
        hook: str = "",
        cta: str = "Learn more at aparsoft.com",
        template_idx: int | None = None,
    ) -> str:
        """Create a Facebook post."""
        if template_idx is None:
            template_idx = random.randint(0, len(FACEBOOK_TEMPLATES) - 1)

        template = FACEBOOK_TEMPLATES[template_idx]
        return template.format(
            hook=hook or "Here's something exciting!",
            body=body,
            cta=cta,
        )

    def rewrite_for_platform(self, original_text: str, target_platform: str) -> str:
        """Adapt content from one platform to another.

        This is a basic transformation — for LLM-powered rewriting,
        use this as a prompt template with OpenClaw or GPT.

        Args:
            original_text: Source content.
            target_platform: linkedin, reddit, or facebook.
        """
        # Truncate based on platform norms
        limits = {"linkedin": 3000, "reddit": 10000, "facebook": 2000}
        max_len = limits.get(target_platform, 3000)
        text = original_text[:max_len]

        if target_platform == "linkedin":
            # Add line breaks for readability
            sentences = text.split(". ")
            text = ".\n\n".join(sentences)
            text += "\n\nThoughts? 👇"
        elif target_platform == "reddit":
            # Reddit prefers direct, no-fluff style
            text = text.replace("🔥", "").replace("💡", "").replace("🚀", "")
        elif target_platform == "facebook":
            if len(text) > 500:
                text = text[:500] + "...\n\nRead more in the comments!"

        return text

    def create_content_brief(
        self,
        topic: str,
        platform: str,
        tone: str = "professional",
        audience: str = "tech professionals",
    ) -> str:
        """Generate a content brief/prompt for LLM content generation.

        Use this prompt with OpenClaw or any LLM to generate full content.
        """
        return f"""Create a {platform} post about: {topic}

Target audience: {audience}
Tone: {tone}
Platform: {platform}
Brand: Aparsoft Private Limited — a tech company building innovative solutions

Requirements for {platform}:
{"- Use line breaks every 1-2 sentences for readability" if platform == "linkedin" else ""}
{"- Start with a compelling hook" if platform == "linkedin" else ""}
{"- Include 3-5 relevant hashtags at the end" if platform == "linkedin" else ""}
{"- Create a clear, descriptive title" if platform == "reddit" else ""}
{"- Be conversational and genuine, avoid marketing-speak" if platform == "reddit" else ""}
{"- Keep it concise and engaging" if platform == "facebook" else ""}
{"- Include a call to action" if platform in ("linkedin", "facebook") else ""}

Write the post now. Make it authentic and engaging."""

    def daily_content_calendar(self, topics: list[str]) -> list[dict]:
        """Generate a simple daily content plan.

        Args:
            topics: List of content topics.

        Returns:
            List of content items with platform, timing, topic.
        """
        platforms = ["linkedin", "reddit", "facebook"]
        times = ["09:00", "12:00", "17:00"]
        today = datetime.now().strftime("%Y-%m-%d")

        calendar = []
        for i, topic in enumerate(topics[:7]):  # Max 7 days
            platform = platforms[i % len(platforms)]
            time = times[i % len(times)]
            calendar.append(
                {
                    "date": today,
                    "time": time,
                    "platform": platform,
                    "topic": topic,
                    "status": "planned",
                    "brief": self.create_content_brief(topic, platform),
                }
            )

        return calendar
