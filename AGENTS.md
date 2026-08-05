# AGENTS.md

## Cursor Cloud specific instructions

### What this is
`Stavki` is a small **Python 3.10+ (stdlib-only)** tennis value-finder for pari.ru. It is a batch/cron script — there is **no long-running server, no database, and no build step**. See `README.md` for the product overview and the value formula.

The tracked code is three importable library modules under `src/` (`model.py`, `value.py`, `telegram_notify.py`). There is currently **no orchestrating entrypoint / CLI and no odds scraper**; the "hourly scan" is intended to be driven by a Cursor Automation cron. Run the modules directly to exercise them.

### Dependencies
No third-party dependencies and no dependency manifest — everything uses the Python standard library. There is nothing to `pip install` for the current code. The startup update script only installs from `requirements.txt` if one is later added, so it is a no-op today.

### Secrets / env var name mismatch (important gotcha)
`src/telegram_notify.py` reads env vars **`TELEGRAM_BOT_TOKEN`** and **`TELEGRAM_CHAT_ID`**. In this environment the injected secrets are named **`TELEGRAM_BOT_Stavki_TOKEN`** and **`TELEGRAM_CHAT_ID`** — so the bot token is under a *different name* than the code expects. When running anything that sends Telegram messages, map it, e.g.:

```bash
TELEGRAM_BOT_TOKEN="$TELEGRAM_BOT_Stavki_TOKEN" python3 your_script.py
```

or pass it explicitly: `telegram_notify.send_message(text, token=..., chat_id=...)`.

### Run / lint / test
Run all commands from the repo root so `src.` imports resolve.

- Lint (byte-compile, since there is no linter configured): `python3 -m compileall src`
- Tests: none exist yet (no test framework configured).
- Run the pipeline (model -> value -> Telegram alert), example:

```bash
TELEGRAM_BOT_TOKEN="$TELEGRAM_BOT_Stavki_TOKEN" python3 -c "
from src.model import PlayerSignals, estimate_match_probs
from src.value import value_pct, is_value
from src import telegram_notify
a = PlayerSignals(name='A', ranking=2, surface_win_rate=0.8, last_10_wins=8)
b = PlayerSignals(name='B', ranking=8, surface_win_rate=0.6, last_10_wins=5)
pa, pb = estimate_match_probs(a, b)
if is_value(pa, 1.90):
    telegram_notify.send_message(f'VALUE {value_pct(pa,1.90):.1f}% A vs B')
"
```

A successful `send_message` returns silently (it raises on non-200). Telegram's `sendMessage` API returns `ok: true` with a `message_id` on delivery.
