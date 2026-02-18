#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw Morning Briefing Skill
Fetches weather, crypto, calendar, reminders, Claude usage and sends HTML email.
"""

import smtplib
import subprocess
import json
import os
import sys
import locale
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from urllib.request import urlopen, Request
from urllib.error import URLError

# ─── Configuration (env vars with defaults) ───────────────────────────────────

WEATHER_CITY = os.environ.get("BRIEFING_WEATHER_CITY", "Maisons-Laffitte,FR")
CRYPTO_IDS = os.environ.get("BRIEFING_CRYPTO_IDS", "bitcoin,ethereum,solana")
CRYPTO_LABELS = os.environ.get("BRIEFING_CRYPTO_LABELS", "BTC,ETH,SOL")
CRYPTO_CURRENCY = os.environ.get("BRIEFING_CRYPTO_CURRENCY", "eur")
ICAL_EXCLUDE = os.environ.get(
    "BRIEFING_ICAL_EXCLUDE",
    "Planning Présentiel,Jours fériés et autres fêtes en France,Mira's Calendar,Famille,Fêtes (France),Anniversaires,Suggestions de Siri"
)
SMTP_SERVER = os.environ.get("BRIEFING_SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("BRIEFING_SMTP_PORT", "587"))
SMTP_FROM = os.environ.get("BRIEFING_SMTP_FROM", "maxime.auburtin@gmail.com")
SMTP_TO = os.environ.get("BRIEFING_SMTP_TO", "maxime@auburt.in")
SMTP_PASS = os.environ.get("BRIEFING_SMTP_PASS", "")
CLAUDE_USAGE_PATH = os.environ.get(
    "BRIEFING_CLAUDE_USAGE_PATH",
    os.path.expanduser("~/.openclaw/workspace/memory/claude-usage-state.json")
)
TZ = os.environ.get("TZ", "Europe/Paris")

# ─── Data fetchers ─────────────────────────────────────────────────────────────

def fetch_weather():
    """Fetch weather from wttr.in"""
    try:
        url = f"https://wttr.in/{WEATHER_CITY}?format=%c+%t+%C+vent:+%w"
        req = Request(url, headers={"User-Agent": "curl/8.0"})
        with urlopen(req, timeout=10) as resp:
            return resp.read().decode("utf-8").strip()
    except Exception as e:
        return f"⚠️ Météo indisponible ({e})"


def fetch_crypto():
    """Fetch crypto prices from CoinGecko"""
    try:
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={CRYPTO_IDS}&vs_currencies={CRYPTO_CURRENCY}"
        req = Request(url, headers={"User-Agent": "OpenClaw-MorningBriefing/1.0"})
        with urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        ids = CRYPTO_IDS.split(",")
        labels = CRYPTO_LABELS.split(",")
        results = []
        cur = CRYPTO_CURRENCY.upper()
        for cid, label in zip(ids, labels):
            price = data.get(cid, {}).get(CRYPTO_CURRENCY, "N/A")
            if isinstance(price, (int, float)):
                price = f"{price:,.2f}".replace(",", " ")
            results.append({"label": label, "price": f"{price} {cur}"})
        return results
    except Exception as e:
        return [{"label": "Error", "price": str(e)}]


def fetch_calendar():
    """Fetch today's events via icalBuddy"""
    try:
        cmd = ["icalBuddy", "-ec", ICAL_EXCLUDE, "eventsToday"]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        output = result.stdout.strip()
        return output if output else "Aucun événement aujourd'hui"
    except FileNotFoundError:
        return "⚠️ icalBuddy non installé"
    except Exception as e:
        return f"⚠️ Erreur calendrier ({e})"


def fetch_reminders():
    """Fetch today's reminders via remindctl"""
    try:
        result = subprocess.run(["remindctl", "show", "today"], capture_output=True, text=True, timeout=15)
        output = result.stdout.strip()
        return output if output else "Aucun rappel pour aujourd'hui"
    except FileNotFoundError:
        return "⚠️ remindctl non installé"
    except Exception as e:
        return f"⚠️ Erreur rappels ({e})"


def fetch_claude_usage():
    """Read Claude usage state JSON"""
    try:
        with open(CLAUDE_USAGE_PATH) as f:
            data = json.load(f)
        return data
    except Exception as e:
        return {"error": str(e)}


# ─── HTML builders ─────────────────────────────────────────────────────────────

def build_weather_html(weather):
    return f"""<div class="section">
    <div class="section-title">🌤️ Météo — {WEATHER_CITY.split(',')[0]}</div>
    <div class="section-content">{weather}</div>
</div>"""


def build_crypto_html(cryptos):
    items = "".join(
        f'<div class="crypto-item"><strong>{c["label"]}:</strong> {c["price"]}</div>'
        for c in cryptos
    )
    return f"""<div class="section">
    <div class="section-title">₿ Crypto</div>
    <div class="section-content"><div class="crypto">{items}</div></div>
</div>"""


def _text_to_html(text):
    """Convert plain text to HTML paragraphs, preserving lines."""
    import html as h
    lines = h.escape(text).split("\n")
    return "<br>".join(lines)


def build_calendar_html(cal_text):
    return f"""<div class="section">
    <div class="section-title">📅 Agenda du jour</div>
    <div class="section-content">{_text_to_html(cal_text)}</div>
</div>"""


def build_reminders_html(rem_text):
    return f"""<div class="section">
    <div class="section-title">📋 Rappels</div>
    <div class="section-content">{_text_to_html(rem_text)}</div>
</div>"""


def build_claude_usage_html(usage):
    if "error" in usage:
        return f"""<div class="section">
    <div class="section-title">🔴 Claude Usage</div>
    <div class="section-content">⚠️ {usage['error']}</div>
</div>"""

    budget = 625.0
    daily = usage.get("daily_costs", {})
    week_total = usage.get("week_total", 0)
    projection = usage.get("week_projection", 0)
    protection = usage.get("protection_mode", False)
    alerts = usage.get("alerts", [])

    # Get last 3 days
    today = datetime.now()
    rows = ""
    for i in range(1, 4):
        day = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        cost = daily.get(day, 0)
        label = f"J-{i}"
        rows += f'<tr><th style="text-align:left;padding:4px 8px">{label}</th><td>${cost:.2f}</td></tr>\n'

    pct = (week_total / budget * 100) if budget else 0
    rows += f'<tr><th style="text-align:left;padding:4px 8px">Semaine</th><td>${week_total:.2f} / ${budget:.0f} ({pct:.0f}%)</td></tr>\n'
    rows += f'<tr><th style="text-align:left;padding:4px 8px">Projection</th><td>${projection:.2f}</td></tr>\n'

    extra = ""
    if protection:
        extra += '<p style="color:#d63384;font-weight:bold">🛡️ Protection mode active</p>'
    if alerts:
        extra += '<p style="color:#dc3545;font-weight:bold">⚠️ Alertes: ' + ", ".join(str(a) for a in alerts) + '</p>'

    return f"""<div class="section">
    <div class="section-title">🔴 Claude Usage</div>
    <div class="section-content">
        <table style="border-collapse:collapse;width:100%">{rows}</table>
        {extra}
    </div>
</div>"""


def build_full_html(date_str, weather_html, crypto_html, cal_html, rem_html, usage_html):
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 20px; background-color: #f8f9fa; }}
.container {{ max-width: 600px; margin: 0 auto; background: white; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); overflow: hidden; }}
.header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px 20px; text-align: center; }}
.header h1 {{ margin: 0; font-size: 28px; }}
.content {{ padding: 30px; }}
.section {{ margin-bottom: 25px; }}
.section-title {{ color: #333; font-size: 20px; font-weight: bold; margin-bottom: 12px; }}
.section-content {{ background: #f8f9fa; padding: 16px; border-radius: 8px; border-left: 4px solid #667eea; }}
.crypto {{ display: flex; gap: 16px; flex-wrap: wrap; }}
.crypto-item {{ background: white; padding: 10px 14px; border-radius: 6px; border: 1px solid #e9ecef; }}
table {{ font-size: 15px; }}
th {{ color: #555; }}
td {{ color: #333; }}
</style>
</head>
<body>
<div class="container">
    <div class="header">
        <h1>🌅 Morning Briefing</h1>
        <p style="margin:10px 0 0;opacity:0.9">{date_str}</p>
    </div>
    <div class="content">
        {weather_html}
        {crypto_html}
        {cal_html}
        {rem_html}
        {usage_html}
    </div>
</div>
</body>
</html>"""


# ─── Email sender ──────────────────────────────────────────────────────────────

def send_email(subject, html_body):
    if not SMTP_PASS:
        print("❌ BRIEFING_SMTP_PASS not set. Aborting.")
        sys.exit(1)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = SMTP_FROM
    msg["To"] = SMTP_TO
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(SMTP_FROM, SMTP_PASS)
    server.send_message(msg)
    server.quit()
    print(f"✅ Email sent to {SMTP_TO}")


# ─── Main ──────────────────────────────────────────────────────────────────────

def main():
    try:
        locale.setlocale(locale.LC_TIME, "fr_FR.UTF-8")
    except Exception:
        pass

    date_str = datetime.now().strftime("%A %d %B %Y")

    print("📡 Fetching weather...")
    weather = fetch_weather()
    print("📡 Fetching crypto...")
    cryptos = fetch_crypto()
    print("📡 Fetching calendar...")
    calendar = fetch_calendar()
    print("📡 Fetching reminders...")
    reminders = fetch_reminders()
    print("📡 Reading Claude usage...")
    usage = fetch_claude_usage()

    html = build_full_html(
        date_str,
        build_weather_html(weather),
        build_crypto_html(cryptos),
        build_calendar_html(calendar),
        build_reminders_html(reminders),
        build_claude_usage_html(usage),
    )

    subject = f"🌅 Morning Briefing — {date_str}"

    if "--dry-run" in sys.argv:
        out = os.path.expanduser("~/morning-briefing-preview.html")
        with open(out, "w") as f:
            f.write(html)
        print(f"📄 Preview saved to {out}")
        return

    send_email(subject, html)


if __name__ == "__main__":
    main()
