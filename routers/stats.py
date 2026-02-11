from aiogram import Router
from aiogram.types import Message

from utils.filters import any_lang
from database import db_get_user_language
from services.dune_stats import fetch_daily_stats

router = Router()


@router.message(any_lang("menu_stats"))
async def send_stats(message: Message):
    lang = db_get_user_language(message.chat.id)

    stats = fetch_daily_stats()
    volume = stats["volume"]
    trades = stats["trades"]
    tvl = stats["tvl"]

    if lang == "ru":
        text = (
            "📊 Статистика Opinion за 24 часа\n\n"
            f"💰 Объём: ${volume:,.2f}\n"
            f"🔄 Сделок: {trades:,}\n"
            f"🔒 TVL: ${tvl:,.2f}\n"
        )
    elif lang == "zh":
        text = (
            "📊 Opinion 24 小时统计\n\n"
            f"💰 交易量: ${volume:,.2f}\n"
            f"🔄 交易次数: {trades:,}\n"
            f"🔒 TVL: ${tvl:,.2f}\n"
        )
    else:
        text = (
            "📊 Opinion 24h Stats\n\n"
            f"💰 Volume: ${volume:,.2f}\n"
            f"🔄 Trades: {trades:,}\n"
            f"🔒 TVL: ${tvl:,.2f}\n"
        )

    await message.answer(text)
