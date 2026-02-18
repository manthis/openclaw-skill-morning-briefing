# 🌅 openclaw-skill-morning-briefing

An [OpenClaw](https://openclaw.io) skill that sends a beautiful daily HTML email briefing.

## What's included

| Section | Source | Fallback |
|---------|--------|----------|
| 🌤️ Weather | [wttr.in](https://wttr.in) | Graceful error message |
| ₿ Crypto | [CoinGecko API](https://coingecko.com) | Error shown inline |
| 📅 Calendar | icalBuddy (macOS) | "icalBuddy not installed" |
| 📋 Reminders | remindctl | "remindctl not installed" |
| 🔴 Claude Usage | Local JSON state file | Error shown inline |

Each section degrades gracefully — if a source is unavailable, the email still sends with the remaining sections.

## Quick Start

```bash
# Clone into your OpenClaw skills directory
git clone https://github.com/manthis/openclaw-skill-morning-briefing.git \
  ~/.openclaw/workspace/skills/morning-briefing

# Preview (no email sent)
python3 ~/.openclaw/workspace/skills/morning-briefing/scripts/morning-briefing.py --dry-run

# Send for real
BRIEFING_SMTP_PASS="your-gmail-app-password" \
BRIEFING_SMTP_FROM="you@gmail.com" \
BRIEFING_SMTP_TO="you@example.com" \
  python3 ~/.openclaw/workspace/skills/morning-briefing/scripts/morning-briefing.py
```

## Configuration

All configuration is done through environment variables. See [SKILL.md](SKILL.md) for the full list.

### Minimal example

```bash
export BRIEFING_SMTP_FROM="you@gmail.com"
export BRIEFING_SMTP_TO="recipient@example.com"
export BRIEFING_SMTP_PASS="your-app-password"
export BRIEFING_WEATHER_CITY="Paris,FR"
```

### Gmail App Password

1. Enable 2FA on your Google account
2. Go to [App Passwords](https://myaccount.google.com/apppasswords)
3. Generate a new app password for "Mail"
4. Use that as `BRIEFING_SMTP_PASS`

## OpenClaw Integration

### As a cron job

Create a cron job in OpenClaw that runs at 7:30 AM:

```
Schedule: 30 7 * * * (Europe/Paris)
Command: BRIEFING_SMTP_PASS='...' python3 ~/.openclaw/workspace/skills/morning-briefing/scripts/morning-briefing.py
```

### Customizing sections

- **Different city:** `BRIEFING_WEATHER_CITY="London,UK"`
- **Different cryptos:** `BRIEFING_CRYPTO_IDS="bitcoin,cardano" BRIEFING_CRYPTO_LABELS="BTC,ADA"`
- **USD prices:** `BRIEFING_CRYPTO_CURRENCY="usd"`
- **Different calendars to exclude:** `BRIEFING_ICAL_EXCLUDE="Calendar1,Calendar2"`

## Requirements

- Python 3.8+ (stdlib only, no pip install needed)
- macOS for icalBuddy/remindctl (optional — other sections work on any OS)

## License

MIT

## Author

[Maxime Auburtin](https://maxime.auburt.in) — Built for [OpenClaw](https://openclaw.io)
