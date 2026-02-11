# routers/start.py

from aiogram import Router
from aiogram.types import Message
from aiogram.filters import CommandStart

from database import db_get_user_language
from keyboards import main_menu
from language import t

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message):
    lang = db_get_user_language(message.chat.id)

    await message.answer(
        t(lang, "start"),
        reply_markup=main_menu(lang),
        parse_mode="HTML",
        disable_web_page_preview=True,
    )

