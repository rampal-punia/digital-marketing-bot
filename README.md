# Digital Marketing Bot

A cross-platform social media management bot for **Ram** and **Aparsoft Private Limited**. Manage LinkedIn, Reddit, and Facebook posts/comments from a single Telegram bot or CLI.

## Features

| Platform   | Post | Comment | Search/Discover | Org Posts |
|------------|------|---------|-----------------|-----------|
| LinkedIn   | ✅   | ✅      | ✅              | ✅ (Aparsoft) |
| Reddit     | ✅   | ✅      | ✅              | —         |
| Facebook   | ✅   | —       | ✅              | ✅ (Page) |
| Telegram   | Bot Interface | — | — | — |

### Interfaces

1. **Telegram Bot** — Chat-based interface with inline buttons and interactive flows
2. **CLI** — `python main.py <command>` for scripting and automation
3. **OpenClaw Agent** — Integrated as a skill; use from WhatsApp or Telegram via OpenClaw

---

## Quick Start

### 1. Install Dependencies

```bash
cd ~/projects/digital-marketing-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Create Your `.env` File

```bash
cp .env.example .env
nano .env    # Fill in credentials (see below)
```

### 3. Start the Bot

```bash
# Telegram bot
python main.py bot

# Or check status
python main.py status
```

---

## Credential Setup (Step by Step)

### Telegram Bot Token

1. Open Telegram and search for **@BotFather**
2. Send `/newbot`
3. Choose a name (e.g., `AparSoft Marketing Bot`)
4. Choose a username (e.g., `aparsoft_marketing_bot`)
5. Copy the token → paste into `.env` as `TELEGRAM_BOT_TOKEN`
6. Send `/setdescription` to BotFather → set a description
7. Send `/setcommands` to BotFather, paste:
   ```
   start - Welcome and status
   help - Show all commands
   status - Check platform connections
   post - Post to any platform (interactive)
   linkedin_post - Post to your LinkedIn
   aparsoft_post - Post as Aparsoft on LinkedIn
   linkedin_comment - Comment on a LinkedIn post
   reddit_post - Post to a subreddit
   reddit_comment - Comment on a Reddit post
   reddit_hot - Hot posts from a subreddit
   reddit_top - Top posts from a subreddit
   facebook_post - Post to Facebook page
   trending - Find trending content
   generate - Generate content ideas
   rewrite - Rewrite text for a platform
   cancel - Cancel current operation
   ```
8. Find your Telegram user ID: message **@userinfobot** on Telegram → it replies with your ID
9. Set `ALLOWED_TELEGRAM_USERS` in `.env` to your Telegram user ID

### LinkedIn

**Option A: Unofficial API (Quick, personal use)**

Uses your LinkedIn login credentials via the `linkedin-api` library (Voyager endpoints). Simple but against LinkedIn TOS — use at your own risk for personal accounts.

1. Set in `.env`:
   ```
   LINKEDIN_EMAIL=your_email@example.com
   LINKEDIN_PASSWORD=your_password
   ```

**Option B: Official Marketing API (For Aparsoft org posts)**

1. Go to [LinkedIn Developer Portal](https://www.linkedin.com/developers/apps)
2. Create a new app for Aparsoft Private Limited
3. Request access to **Community Management API** product
4. Get OAuth 2.0 access token with scopes: `w_member_social`, `w_organization_social`
5. Find Aparsoft's organization ID from the company page URL
6. Set in `.env`:
   ```
   LINKEDIN_ACCESS_TOKEN=your_access_token
   LINKEDIN_ORGANIZATION_ID=your_org_id
   ```

### Reddit

1. Go to [Reddit App Preferences](https://www.reddit.com/prefs/apps)
2. Click **"create another app..."** at the bottom
3. Fill in:
   - Name: `DigitalMarketingBot`
   - Type: **script**
   - Redirect URI: `http://localhost:8080`
4. Copy the **client ID** (string under the app name) and **secret**
5. Set in `.env`:
   ```
   REDDIT_CLIENT_ID=your_client_id
   REDDIT_CLIENT_SECRET=your_secret
   REDDIT_USERNAME=your_reddit_username
   REDDIT_PASSWORD=your_reddit_password
   REDDIT_USER_AGENT=DigitalMarketingBot/1.0 (by u/your_username)
   ```

### Facebook

1. Go to [Meta Developer Portal](https://developers.facebook.com/)
2. Create an app → select **Business** type
3. Add the **Pages API** product
4. In Graph API Explorer:
   - Select your app
   - Select your Page
   - Request permissions: `pages_manage_posts`, `pages_read_engagement`
   - Generate a **Page Access Token** (extend to long-lived if possible)
5. Get your Page ID from [Graph API Explorer](https://developers.facebook.com/tools/explorer/) → `GET /me/accounts`
6. Set in `.env`:
   ```
   FACEBOOK_PAGE_ID=your_page_id
   FACEBOOK_PAGE_ACCESS_TOKEN=your_page_token
   ```

---

## CLI Usage

```bash
# Check which platforms are configured
python main.py status

# ── LinkedIn ──
python main.py linkedin post "Excited about our new product launch! #tech #startup"
python main.py linkedin org-post "Aparsoft is hiring! Check out openings at..."
python main.py linkedin comment "urn:li:activity:1234567890" "Great post!"
python main.py linkedin search "AI startups" --limit 5

# ── Reddit ──
python main.py reddit post technology "Amazing new AI tool" --body "Check this out..."
python main.py reddit link programming "Useful resource" "https://example.com"
python main.py reddit comment "abc123" "This is really helpful, thanks!"
python main.py reddit hot technology --limit 10
python main.py reddit top startup --time month --limit 5

# ── Facebook ──
python main.py facebook post "New blog post from Aparsoft!" --link "https://aparsoft.com/blog"
python main.py facebook posts --limit 5

# ── Content ──
python main.py trending --subs "technology,marketing,startup" --limit 5
python main.py generate "AI in healthcare" --platform linkedin
```

## Telegram Bot Commands

Once the bot is running, open your bot in Telegram and use:

| Command | Description |
|---------|-------------|
| `/start` | Welcome message + connection status |
| `/help` | Full command list |
| `/status` | Check which platforms are connected |
| `/post` | Interactive posting — choose platform, enter content |
| `/linkedin_post <text>` | Quick LinkedIn post |
| `/aparsoft_post <text>` | Post as Aparsoft on LinkedIn |
| `/linkedin_comment <urn> <text>` | Comment on LinkedIn post |
| `/reddit_post <subreddit> <title> \| <body>` | Post to Reddit |
| `/reddit_comment <post_id> <text>` | Comment on a Reddit post |
| `/reddit_hot <subreddit>` | Trending posts from a subreddit |
| `/reddit_top <subreddit>` | Top posts from a subreddit |
| `/facebook_post <text>` | Post to Facebook page |
| `/trending` | Discover trending content |
| `/generate <topic>` | Generate content ideas |
| `/rewrite <text>` | Rewrite text for a platform |
| `/cancel` | Cancel current interactive flow |

The bot also responds to free-text messages with quick-action buttons.

---

## OpenClaw Integration

This bot is also registered as an OpenClaw skill. If you have OpenClaw running with Telegram or WhatsApp, the agent can execute marketing commands for you.

Example (chat with your OpenClaw agent):
> "Post to LinkedIn: Excited about our new AI product launch!"

The agent will use the CLI to execute:
```bash
cd ~/projects/digital-marketing-bot && source .venv/bin/activate && python main.py linkedin post "Excited about our new AI product launch!"
```

The skill file is at `~/.openclaw/workspace/skills/DIGITAL-MARKETING.SKILL.md`.

---

## Project Structure

```
digital-marketing-bot/
├── main.py              # CLI entry point (click)
├── config.py            # Centralized config from .env
├── requirements.txt     # Python dependencies
├── .env.example         # Template for credentials
├── .gitignore
├── bot/
│   └── telegram_bot.py  # Telegram bot (python-telegram-bot)
├── platforms/
│   ├── linkedin.py      # LinkedIn client (unofficial + official API)
│   ├── reddit.py        # Reddit client (PRAW)
│   └── facebook.py      # Facebook client (Graph API v24.0)
├── content/
│   ├── scraper.py       # Content discovery & trending topics
│   └── generator.py     # Content templates & briefs
└── utils/
    └── helpers.py        # Logging, formatting, utilities
```

## Security Notes

- **Never commit `.env`** — it's in `.gitignore`
- The bot only responds to Telegram user IDs listed in `ALLOWED_TELEGRAM_USERS`
- LinkedIn unofficial API uses your login credentials — use at your own risk
- Facebook Page tokens expire — extend to long-lived tokens when possible
- Reddit OAuth tokens auto-refresh via PRAW

---

## License

Private — for Ram & Aparsoft Private Limited internal use.
