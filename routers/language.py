from aiogram import Router, F
from aiogram.types import Message

from database import db_set_user_language, db_get_user_language, db_get_market_tracking
from keyboards import main_menu, language_menu
from utils.filters import any_lang

router = Router()


@router.message(any_lang("menu_language"))
async def open_language(message: Message):
    lang = db_get_user_language(message.chat.id)

    text = {
        "ru": "Выбери язык:",
        "zh": "请选择语言：",
        "en": "Choose language:",
    }.get(lang, "Choose language:")

    await message.answer(text, reply_markup=language_menu())


@router.message(F.text == "English 🇬🇧")
async def set_en(message: Message):
    db_set_user_language(message.chat.id, "en")
    track = db_get_market_tracking(message.chat.id)
    await message.answer("Language set to English", reply_markup=main_menu("en", track))


@router.message(F.text == "Русский 🇷🇺")
async def set_ru(message: Message):
    db_set_user_language(message.chat.id, "ru")
    track = db_get_market_tracking(message.chat.id)
    await message.answer("Язык установлен", reply_markup=main_menu("ru", track))


@router.message(F.text == "中文 🇨🇳")
async def set_zh(message: Message):
    db_set_user_language(message.chat.id, "zh")
    track = db_get_market_tracking(message.chat.id)
    await message.answer("语言已切换", reply_markup=main_menu("zh", track))


@router.message(F.text == "⬅️ Back")
async def back(message: Message):
    lang = db_get_user_language(message.chat.id)
    track = db_get_market_tracking(message.chat.id)

    text = {
        "ru": "Главное меню",
        "zh": "主菜单",
        "en": "Main menu",
    }.get(lang, "Main menu")

    await message.answer(text, reply_markup=main_menu(lang, track))
