# market_tracker.py

import asyncio
import logging
import sqlite3
import time
import os
from typing import List, Dict, Optional

from config import OPINION_API_KEY, OPINION_BASE_URL
from services.opinion_api import OpinionAPI
from database import DB_PATH
from language import t
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

log = logging.getLogger("market_tracker")

print("USING MARKET_TRACKER:", os.path.abspath(__file__))

CHECK_INTERVAL = 10
CACHE_TTL = 15

last_sent_market_id: Optional[int] = None
_cached_markets: List[Dict] = []
_cache_time: float = 0.0

api = OpinionAPI(
    api_key=OPINION_API_KEY,
    base_url=OPINION_BASE_URL,
)


def is_daily_market(title: str) -> bool:
    title = (title or "").strip().lower()
    return (
        title.startswith("bitcoin up or down")
        or title.startswith("eth up or down")
    )


def build_message(lang: str, title: str, market_id: int):
    text = (
        f"{t(lang, 'new_market_notify')}\n\n"
        f"▶️ {title}\n\n"
        "<a href='https://x.com/opiniontools'>X</a> | "
        "<a href='https://t.me/opiniontools'>Telegram channel</a>"
    )

    url = f"https://app.opinion.trade/detail?topicId={market_id}&type=multi"
    return text, url


async def _get_cached_markets(limit: int = 20) -> List[Dict]:
    global _cached_markets, _cache_time

    now = time.time()
    if _cached_markets and (now - _cache_time) < CACHE_TTL:
        return _cached_markets

    markets = await api.get_recent_markets(limit=limit)
    _cached_markets = markets or []
    _cache_time = now
    return _cached_markets


def _pick_market(markets: List[Dict]) -> Optional[Dict]:
    global last_sent_market_id

    for m in markets:
        title = m.get("marketTitle")
        market_id = m.get("marketId")

        if not title or not market_id:
            continue
        if is_daily_market(title):
            continue

        if last_sent_market_id is not None and int(market_id) == int(last_sent_market_id):
            break

        return m

    return None


async def start_market_tracker(bot):
    global last_sent_market_id

    log.info("🆕 Market tracker started")

    while True:
        try:
            markets = await _get_cached_markets(limit=20)
            if not markets:
                await asyncio.sleep(CHECK_INTERVAL)
                continue

            market = _pick_market(markets)
            if not market:
                await asyncio.sleep(CHECK_INTERVAL)
                continue

            title = market["marketTitle"].strip()
            market_id = int(market["marketId"])

            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()

            c.execute("SELECT 1 FROM known_markets WHERE market_id=?", (market_id,))
            if c.fetchone():
                conn.close()
                await asyncio.sleep(CHECK_INTERVAL)
                continue

            c.execute("INSERT INTO known_markets (market_id) VALUES (?)", (market_id,))
            conn.commit()

            c.execute("""
                SELECT chat_id, language
                FROM users
                WHERE track_new_markets = 1
            """)
            users = c.fetchall()
            conn.close()

            for chat_id, lang in users:
                try:
                    text, url = build_message(lang, title, market_id)
                    await bot.send_message(
                        chat_id=chat_id,
                        text=text,
                        parse_mode="HTML",
                        disable_web_page_preview=True,
                        reply_markup={
                            "inline_keyboard": [[
                                {"text": t(lang, "view_market"), "url": url}
                            ]]
                        },
                    )
                except Exception as e:
                    if "chat not found" in str(e).lower():
                        log.warning(f"Chat {chat_id} not found — skip")
                        continue
                    log.error(f"Send error to {chat_id}: {e}")

            last_sent_market_id = market_id

        except Exception:
            log.exception("Market tracker error")

        await asyncio.sleep(CHECK_INTERVAL)
