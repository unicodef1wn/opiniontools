import asyncio
import logging
import sqlite3
from html import escape
from functools import partial

from database import DB_PATH, db_get_user_language
from services.opinion_analytics import get_wallet_bets
from language import t

log = logging.getLogger("order_tracker")

# 🔧 НАСТРОЙКИ
CHECK_INTERVAL = 30          # было 60, но теперь безопасно
CHECK_DEPTH = 10
MAX_PARALLEL_REQUESTS = 2    # ⛔ не больше 2 HTTP одновременно
HTTP_TIMEOUT = 15

SEM = asyncio.Semaphore(MAX_PARALLEL_REQUESTS)


def make_bet_hash(bet: dict) -> str:
    return f"{bet['side']}_{bet['asset']}_{bet['amount']}_{bet.get('topic_id')}"


def format_wallet_line(addr: str, lang: str) -> str:
    short = f"{addr[:6]}…{addr[-4:]}"
    return f"👤 <b>{t(lang, 'wallet')}:</b> <code>{short}</code>\n\n"


def format_bet_message(bet: dict, lang: str) -> tuple[str, str | None]:
    shares = bet["shares"]
    if shares >= 1_000_000:
        shares_str = f"{shares / 1_000_000:.2f}M"
    elif shares >= 1_000:
        shares_str = f"{shares / 1_000:.2f}K"
    else:
        shares_str = f"{shares:.2f}"

    side_key = "buy" if bet["side"] == "BUY" else "sell"
    side_text = t(lang, side_key)

    market_title = escape(bet["market_title"])

    link = None
    if bet.get("topic_id"):
        link = (
            "https://app.opinion.trade/detail"
            f"?topicId={bet['topic_id']}&type=multi"
        )

    text = (
        f"<b>{t(lang, 'new_trade_title')}</b>\n\n"
        f"▶️ <b>{market_title}</b>\n\n"
        f"🟢 {side_text} • {bet['asset']}\n"
        f"💰 {t(lang, 'shares')}: <code>{shares_str}</code>\n"
        f"💵 {t(lang, 'price')}: <code>{bet['price']:.2f}</code>\n"
        f"💸 {t(lang, 'total')}: <code>${bet['amount']:,.2f}</code>"
    )

    return text, link


async def _fetch_bets_safe(addr: str):
    """
    Выполняем блокирующий HTTP в executor,
    чтобы не убивать event loop Telegram
    """
    loop = asyncio.get_running_loop()
    func = partial(
        get_wallet_bets,
        addr,
        page=1,
        page_size=CHECK_DEPTH,
    )
    return await loop.run_in_executor(None, func)


async def start_order_tracker(bot):
    log.info("🛰 OpinionAnalytics tracker started")

    while True:
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()

            c.execute("""
                SELECT id, chat_id, external_addr
                FROM wallets
            """)
            wallets = c.fetchall()

            for wallet_id, chat_id, addr in wallets:
                async with SEM:
                    try:
                        lang = db_get_user_language(chat_id)

                        bets = await asyncio.wait_for(
                            _fetch_bets_safe(addr),
                            timeout=HTTP_TIMEOUT,
                        )

                        if not bets:
                            continue

                        for bet in reversed(bets):
                            bet_hash = make_bet_hash(bet)

                            c.execute("""
                                SELECT 1 FROM known_orders
                                WHERE wallet_id=? AND order_hash=?
                            """, (wallet_id, bet_hash))

                            if c.fetchone():
                                continue

                            c.execute("""
                                INSERT OR IGNORE INTO known_orders
                                (wallet_id, order_hash, last_fill_time)
                                VALUES (?, ?, 0)
                            """, (wallet_id, bet_hash))
                            conn.commit()

                            wallet_line = format_wallet_line(addr, lang)
                            text, link = format_bet_message(bet, lang)
                            full_text = wallet_line + text

                            if link:
                                await bot.send_message(
                                    chat_id=chat_id,
                                    text=full_text,
                                    parse_mode="HTML",
                                    reply_markup={
                                        "inline_keyboard": [[
                                            {
                                                "text": t(lang, "view_market"),
                                                "url": link,
                                            }
                                        ]]
                                    }
                                )
                            else:
                                await bot.send_message(
                                    chat_id=chat_id,
                                    text=full_text,
                                    parse_mode="HTML",
                                )

                    except asyncio.TimeoutError:
                        log.warning(f"Wallet {addr} timeout")
                    except Exception as e:
                        log.warning(f"Wallet {addr} error: {e}")

            conn.close()

        except Exception as e:
            log.error(f"Tracker loop error: {e}")

        await asyncio.sleep(CHECK_INTERVAL)
