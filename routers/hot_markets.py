# routers/hot_markets.py

from aiogram import Router
from aiogram.types import Message

from services.hot_markets import OpinionHotMarkets
from database import db_get_user_language
from language import t
from utils.filters import any_lang

router = Router()
hot_markets = OpinionHotMarkets()


@router.message(any_lang("menu_hot_markets"))
async def hot_markets_handler(message: Message):
    lang = db_get_user_language(message.chat.id)

    await message.answer(t(lang, "loading"))

    markets = await hot_markets.get_top_markets(limit=20)
    if not markets:
        await message.answer(t(lang, "no_data"))
        return

    lines = [
        t(lang, "hot_markets_title"),
        "",
    ]

    for i, m in enumerate(markets, 1):
        title = (
            m.get("question")
            or m.get("marketTitle")
            or m.get("title")
            or "—"
        )
        volume = m.get("volume24h", 0)
        url = hot_markets.market_url(m)

        try:
            volume = f"{float(volume):,.2f}"
        except Exception:
            volume = str(volume)

        if url:
            lines.append(f"{i}. <a href='{url}'><b>{title}</b></a>")
        else:
            lines.append(f"{i}. <b>{title}</b>")

        lines.append(f"💰 {volume}")
        lines.append("")

    await message.answer(
        "\n".join(lines),
        parse_mode="HTML",
        disable_web_page_preview=True,
    )
