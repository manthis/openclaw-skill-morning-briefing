# Morning Briefing Skill

**Purpose:** Send a daily HTML email briefing with weather, crypto prices, calendar, reminders, and Claude API usage stats.

## Overview

Aggregates 5 data sources into a beautifully formatted HTML email sent via SMTP (Gmail STARTTLS by default). Designed for OpenClaw cron jobs.

## Features

- **🌤️ Weather** — Current conditions via wttr.in
- **₿ Crypto** — Live prices from CoinGecko API (BTC, ETH, SOL)
- **📅 Calendar** — Today's events via icalBuddy (macOS)
- **📋 Reminders** — Today's reminders via remindctl
- **🔴 Claude Usage** — Daily costs, weekly budget tracking, protection mode alerts
- **📧 HTML Email** — Responsive, styled email with gradient header and sections

## Requirements

- **Python 3.8+** (uses only stdlib: smtplib, urllib, json, subprocess)
- **icalBuddy** — `brew install ical-buddy` (macOS only, optional)
- **remindctl** — OpenClaw reminders CLI (optional)
- **jq** — Not required (Python handles JSON)

## Installation

```bash
# Clone
git clone https://github.com/manthis/openclaw-skill-morning-briefing.git \
  ~/.openclaw/workspace/skills/morning-briefing

# Or copy script to ~/bin
cp ~/.openclaw/workspace/skills/morning-briefing/scripts/morning-briefing.py ~/bin/
chmod +x ~/bin/morning-briefing.py
```

## Configuration

All settings via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `BRIEFING_WEATHER_CITY` | `Maisons-Laffitte,FR` | City for wttr.in |
| `BRIEFING_CRYPTO_IDS` | `bitcoin,ethereum,solana` | CoinGecko coin IDs |
| `BRIEFING_CRYPTO_LABELS` | `BTC,ETH,SOL` | Display labels |
| `BRIEFING_CRYPTO_CURRENCY` | `eur` | Price currency |
| `BRIEFING_ICAL_EXCLUDE` | *(see script)* | Calendars to exclude |
| `BRIEFING_SMTP_SERVER` | `smtp.gmail.com` | SMTP server |
| `BRIEFING_SMTP_PORT` | `587` | SMTP port |
| `BRIEFING_SMTP_FROM` | *(required)* | Sender email |
| `BRIEFING_SMTP_TO` | *(required)* | Recipient email |
| `BRIEFING_SMTP_PASS` | *(required)* | SMTP password/app password |
| `BRIEFING_CLAUDE_USAGE_PATH` | `~/.openclaw/workspace/memory/claude-usage-state.json` | Claude usage JSON |
| `TZ` | `Europe/Paris` | Timezone |

## Usage

### Standalone

```bash
# Send email
BRIEFING_SMTP_PASS="your-app-password" python3 scripts/morning-briefing.py

# Preview only (saves HTML file, no email)
python3 scripts/morning-briefing.py --dry-run
```

### OpenClaw Cron Job

```json
{
  "name": "Morning Briefing",
  "schedule": { "kind": "cron", "expr": "30 7 * * *", "tz": "Europe/Paris" },
  "payload": {
    "kind": "agentTurn",
    "message": "Run: BRIEFING_SMTP_PASS='...' python3 ~/.openclaw/workspace/skills/morning-briefing/scripts/morning-briefing.py"
  }
}
```

## Output

Responsive HTML email with:
- Purple gradient header with date
- Weather conditions
- Crypto price cards
- Calendar events
- Reminders
- Claude usage table with budget tracking and alerts

## Security

- SMTP password via env var only (never hardcoded in production)
- Default values in script are for convenience; override with env vars
- No data leaves the machine except via the configured SMTP server

## Author

Created for OpenClaw by Maxime Auburtin
