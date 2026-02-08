"""Centralized configuration loaded from .env file."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
_env_path = Path(__file__).parent / ".env"
load_dotenv(_env_path)


class Config:
    """App configuration — all values from environment."""

    # Telegram
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    ALLOWED_TELEGRAM_USERS: list[int] = [
        int(uid.strip())
        for uid in os.getenv("ALLOWED_TELEGRAM_USERS", "").split(",")
        if uid.strip().isdigit()
    ]

    # LinkedIn
    LINKEDIN_EMAIL: str = os.getenv("LINKEDIN_EMAIL", "")
    LINKEDIN_PASSWORD: str = os.getenv("LINKEDIN_PASSWORD", "")
    LINKEDIN_ACCESS_TOKEN: str = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
    LINKEDIN_ORGANIZATION_ID: str = os.getenv("LINKEDIN_ORGANIZATION_ID", "")

    # Reddit
    REDDIT_CLIENT_ID: str = os.getenv("REDDIT_CLIENT_ID", "")
    REDDIT_CLIENT_SECRET: str = os.getenv("REDDIT_CLIENT_SECRET", "")
    REDDIT_USERNAME: str = os.getenv("REDDIT_USERNAME", "")
    REDDIT_PASSWORD: str = os.getenv("REDDIT_PASSWORD", "")
    REDDIT_USER_AGENT: str = os.getenv(
        "REDDIT_USER_AGENT", "DigitalMarketingBot/1.0"
    )

    # Facebook
    FACEBOOK_PAGE_ID: str = os.getenv("FACEBOOK_PAGE_ID", "")
    FACEBOOK_PAGE_ACCESS_TOKEN: str = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN", "")

    # General
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    @classmethod
    def validate(cls) -> dict[str, bool]:
        """Check which platforms have valid credentials configured."""
        return {
            "telegram": bool(cls.TELEGRAM_BOT_TOKEN),
            "linkedin": bool(cls.LINKEDIN_EMAIL and cls.LINKEDIN_PASSWORD),
            "linkedin_official": bool(cls.LINKEDIN_ACCESS_TOKEN),
            "reddit": bool(
                cls.REDDIT_CLIENT_ID
                and cls.REDDIT_CLIENT_SECRET
                and cls.REDDIT_USERNAME
            ),
            "facebook": bool(
                cls.FACEBOOK_PAGE_ID and cls.FACEBOOK_PAGE_ACCESS_TOKEN
            ),
        }

    @classmethod
    def summary(cls) -> str:
        """Return a human-readable config status."""
        v = cls.validate()
        lines = ["Platform Configuration Status:"]
        for platform, ok in v.items():
            icon = "✅" if ok else "❌"
            lines.append(f"  {icon} {platform}")
        return "\n".join(lines)
