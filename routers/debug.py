from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

router = Router()


@router.message(Command("debug"))
async def debug_handler(message: Message):
    """
    Debug-команда.
    Проверяет, что бот жив и принимает апдейты.
    """
    await message.answer(
        "🛠 <b>DEBUG</b>\n\n"
        "✅ Bot is alive\n"
        "✅ Routers working\n"
        "✅ Messages handled"
    )


@router.message(Command("ping"))
async def ping_handler(message: Message):
    """
    Быстрый health-check
    """
    await message.answer("🏓 pong")
