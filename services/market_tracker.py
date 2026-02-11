import asyncio
import aiohttp
import sqlite3
import logging

log = logging.getLogger("market_tracker")

API_URL = "https://proxy.opinion.trade:8443/api/bsc/api/v2/topic?page=1&limit=20&sortBy=1&chainId=56&labelId=&status=2&isShow=1&topicType=2&indicatorType=0"


async def fetch_markets():
    """Получение реальных новых маркетов с официального Opinion API."""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(API_URL) as resp:
                if resp.status != 200:
                    log.error(f"API returned {resp.status}")
                    return []

                data = await resp.json()
                return data.get("data", {}).get("list", [])
    except Exception as e:
        log.error(f"Ошибка загрузки маркетов: {e}")
        return []


def known_market_exists(mid: str) -> bool:
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("SELECT 1 FROM known_markets WHERE market_id=?", (mid,))
    r = c.fetchone()
    conn.close()
    return r is not None


def save_market_id(mid: str):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO known_markets(market_id) VALUES (?)", (mid,))
    conn.commit()
    conn.close()


def get_subscribers():
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("SELECT chat_id, language FROM users WHERE track_new_markets=1")
    rows = c.fetchall()
    conn.close()
    return rows


async def start_market_tracker(bot):
    """Фоновый процесс отслеживания самых новых маркетов."""
    log.info("Real market tracker started!")

    # создаём таблицу
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS known_markets (
            market_id TEXT PRIMARY KEY
        )
    """)
    conn.commit()
    conn.close()

    while True:
        markets = await fetch_markets()
        if not markets:
            await asyncio.sleep(10)
            continue

        new_markets = []

        for m in markets:
            mid = str(m.get("id"))
            if not known_market_exists(mid):
                new_markets.append(m)
                save_market_id(mid)

        if new_markets:
            subs = get_subscribers()

            for m in new_markets:
                mid = m.get("id")
                title = m.get("title", "Unknown Market")
                cat = m.get("categoryName", "Unknown")

                # 🔗 Генерируем ссылку на маркет
                url = f"https://opinion.market/market/{mid}"

                for chat_id, lang in subs:
                    try:
                        if lang == "ru":
                            text = (
                                f"🆕 <b>Новый маркет!</b>\n"
                                f"📌 {title}\n"
                                f"🏷 Категория: {cat}\n\n"
                                f"🔗 <a href=\"{url}\">Открыть маркет</a>"
                            )
                        else:
                            text = (
                                f"🆕 <b>New Market!</b>\n"
                                f"📌 {title}\n"
                                f"🏷 Category: {cat}\n\n"
                                f"🔗 <a href=\"{url}\">Open market</a>"
                            )

                        await bot.send_message(chat_id, text, disable_web_page_preview=True)
                    except Exception as e:
                        log.error(f"Ошибка отправки пользователю {chat_id}: {e}")

        await asyncio.sleep(12)
