# bot_stats.py
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

from database import db_count_users, db_count_wallets

router = Router()  # Создаем отдельный Router для статистики

@router.message(Command("novogodniy_demon_ramsey"), F.from_user.id.in_({5686164008, 5765110867}))
async def send_bot_stats(message: Message) -> None:
    """Обработчик команды /novogodniy_demon_ramsey: отправляет статистику бота."""
    # Получаем текущее количество пользователей и кошельков из БД
    user_count = db_count_users()
    wallet_count = db_count_wallets()

    # Формируем текст ответа с форматированием и эмодзи
    text = (
        "📊 <b>Статистика бота:</b>\n"
        f"👥 Пользователей: <b>{user_count}</b>\n"
        f"💰 Кошельков: <b>{wallet_count}</b>"
    )
    # Отправляем сообщение с HTML-разметкой (parse_mode="HTML")
    await message.answer(text, parse_mode="HTML")
