# Stavki — tennis value finder (pari.ru)

Hourly scan of tennis odds on pari.ru. Finds markets where **edge > 5%** vs an internal probability model and sends alerts to Telegram.

## Value formula

```
implied_prob = 1 / decimal_odds
edge = model_prob - implied_prob
value_pct = edge / implied_prob * 100
```

Alert when `value_pct > 5`.

## Setup

1. Install [Git](https://git-scm.com/download/win) and push this folder to GitHub (needed for Cursor Cloud Automations).
2. Create a Telegram bot via [@BotFather](https://t.me/BotFather) → `/newbot`.
3. Get your chat id (message the bot, then open `https://api.telegram.org/bot<TOKEN>/getUpdates`).
4. Put secrets in Cloud Agent / `.env` (never commit them):

```
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...
```

5. Enable the Cursor Automation (hourly cron) that runs the scan and posts matches.
