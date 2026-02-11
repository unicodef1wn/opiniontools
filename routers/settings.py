from aiogram import Router
from aiogram.types import Message

from database import db_toggle_market_tracking, db_get_market_tracking, db_get_user_language
from keyboards import main_menu
from language import t
from utils.filters import any_lang

router = Router()


@router.message(any_lang("track_markets_on"))
@router.message(any_lang("track_markets_off"))
async def toggle_market_tracking(message: Message):
    lang = db_get_user_language(message.chat.id)

    enabled = db_toggle_market_tracking(message.chat.id)
    track_now = db_get_market_tracking(message.chat.id)

    # коротко и понятно + на языке юзера
    if enabled:
        text = f"{t(lang, 'track_markets_on')} ✅"
    else:
        text = f"{t(lang, 'track_markets_off')} ✅"

    await message.answer(text, reply_markup=main_menu(lang, track_now))
