from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from database import (
    init_db,
    db_get_wallets,
    db_add_wallet,
    db_delete_wallet,
    db_update_wallet_mode,
    db_get_user_language,
    db_set_user_language,
    db_toggle_market_tracking,
)
from services.user_utils import get_user_language

router = Router()


@router.message(F.text.startswith(("👛", "My wallets")))
async def my_wallets(message: Message, state: FSMContext):
    await state.clear()

    chat_id = message.chat.id
    lang = get_user_language(chat_id)

    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE chat_id=?", (chat_id,))
    row = c.fetchone()
    conn.close()

    if not row:
        await message.answer("Ошибка пользователя.")
        return

    user_id = row[0]

    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT id, external_addr, track_buy, track_sell
        FROM wallets WHERE user_id=?
    """, (user_id,))
    wallets = c.fetchall()
    conn.close()

    if not wallets:
        await message.answer(
            "У вас нет добавленных кошельков." if lang == "ru" else "You have no wallets."
        )
        return

    text = "Ваши кошельки:\n\n" if lang == "ru" else "Your wallets:\n\n"
    kb = InlineKeyboardMarkup(inline_keyboard=[])

    for wid, addr, tb, ts in wallets:
        mode = "BUY+SELL" if (tb and ts) else ("BUY" if tb else "SELL")
        text += f"{addr} → {mode}\n"
        kb.inline_keyboard.append([
            InlineKeyboardButton(
                text=addr,
                callback_data=f"wallet_{wid}"
            )
        ])

    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data.regexp(r"^wallet_\d+$"))
async def wallet_menu(callback):
    wallet_id = int(callback.data.split("_")[1])
    chat_id = callback.message.chat.id
    lang = get_user_language(chat_id)

    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT external_addr FROM wallets WHERE id=?", (wallet_id,))
    row = c.fetchone()
    conn.close()

    if not row:
        await callback.message.answer("Ошибка.")
        return

    addr = row[0]

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🛠 Изменить режим" if lang == "ru" else "🛠 Change mode",
                callback_data=f"editmode_{wallet_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text="🗑 Удалить" if lang == "ru" else "🗑 Delete",
                callback_data=f"delete_{wallet_id}"
            )
        ]
    ])

    await callback.message.answer(
        text=f"Кошелек {addr}" if lang == "ru" else f"Wallet {addr}",
        reply_markup=kb
    )


@router.callback_query(F.data.startswith("delete_"))
async def wallet_delete(callback):
    wallet_id = int(callback.data.split("_")[1])
    chat_id = callback.message.chat.id
    lang = get_user_language(chat_id)

    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM wallets WHERE id=?", (wallet_id,))
    c.execute("DELETE FROM known_orders WHERE wallet_id=?", (wallet_id,))
    conn.commit()
    conn.close()

    await callback.message.answer(
        "Кошелек удалён." if lang == "ru" else "Wallet deleted."
    )


@router.callback_query(F.data.startswith("editmode_"))
async def wallet_edit_mode(callback):
    wallet_id = int(callback.data.split("_")[1])
    chat_id = callback.message.chat.id
    lang = get_user_language(chat_id)

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="Покупки" if lang == "ru" else "Buy",
                callback_data=f"setmode_{wallet_id}_buy"
            )
        ],
        [
            InlineKeyboardButton(
                text="Продажи" if lang == "ru" else "Sell",
                callback_data=f"setmode_{wallet_id}_sell"
            )
        ],
        [
            InlineKeyboardButton(
                text="Все" if lang == "ru" else "All",
                callback_data=f"setmode_{wallet_id}_all"
            )
        ]
    ])

    await callback.message.answer(
        text="Выберите режим:" if lang == "ru" else "Choose mode:",
        reply_markup=kb
    )


@router.callback_query(F.data.startswith("setmode_"))
async def wallet_set_mode(callback):
    _, wid, mode = callback.data.split("_")
    wid = int(wid)
    chat_id = callback.message.chat.id
    lang = get_user_language(chat_id)

    track_buy = int(mode in ["buy", "all"])
    track_sell = int(mode in ["sell", "all"])

    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "UPDATE wallets SET track_buy=?, track_sell=? WHERE id=?",
        (track_buy, track_sell, wid)
    )
    conn.commit()
    conn.close()

    await callback.message.answer(
        "Настройки обновлены." if lang == "ru" else "Settings updated."
    )
