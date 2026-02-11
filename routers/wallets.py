from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from database import (
    db_get_wallets,
    db_add_wallet_safe,
    db_update_wallet_mode,
    db_delete_wallet,
    db_get_user_language,
    db_get_market_tracking,
)
from keyboards import track_mode_keyboard, main_menu
from language import t
from utils.filters import any_lang

router = Router()


class WalletAdd(StatesGroup):
    waiting_wallet = State()
    waiting_mode = State()


@router.message(any_lang("menu_add_wallets"))
async def add_wallet(message: Message, state: FSMContext):
    lang = db_get_user_language(message.chat.id)
    track = db_get_market_tracking(message.chat.id)

    await state.clear()
    await message.answer(t(lang, "enter_wallets"), reply_markup=main_menu(lang, track))
    await state.set_state(WalletAdd.waiting_wallet)


@router.message(WalletAdd.waiting_wallet)
async def wallet_input(message: Message, state: FSMContext):
    lang = db_get_user_language(message.chat.id)

    addr = (message.text or "").strip().lower()
    if not addr.startswith("0x") or len(addr) != 42:
        err = {
            "ru": "Неверный адрес кошелька",
            "zh": "钱包地址不正确",
            "en": "Invalid wallet address",
        }.get(lang, "Invalid wallet address")
        await message.answer(err)
        return

    await state.update_data(wallet=addr)
    await message.answer(
        t(lang, "what_to_track"),
        reply_markup=track_mode_keyboard(lang),
    )
    await state.set_state(WalletAdd.waiting_mode)


@router.message(WalletAdd.waiting_mode)
async def wallet_mode(message: Message, state: FSMContext):
    lang = db_get_user_language(message.chat.id)
    track = db_get_market_tracking(message.chat.id)

    text = (message.text or "").strip()

    buy_txt = t(lang, "buy")
    sell_txt = t(lang, "sell")
    all_txt = t(lang, "all")

    if text == buy_txt:
        buy, sell = 1, 0
    elif text == sell_txt:
        buy, sell = 0, 1
    elif text == all_txt:
        buy, sell = 1, 1
    else:
        msg = {
            "ru": f"Выбери: {buy_txt} / {sell_txt} / {all_txt}",
            "zh": f"请选择：{buy_txt} / {sell_txt} / {all_txt}",
            "en": f"Choose: {buy_txt} / {sell_txt} / {all_txt}",
        }.get(lang, f"Choose: {buy_txt} / {sell_txt} / {all_txt}")
        await message.answer(msg)
        return

    data = await state.get_data()
    addr = data["wallet"]

    db_add_wallet_safe(
        chat_id=message.chat.id,
        external_addr=addr,
        track_buy=buy,
        track_sell=sell,
    )

    await state.clear()
    await message.answer(t(lang, "wallets_added"), reply_markup=main_menu(lang, track))


@router.message(any_lang("menu_my_wallets"))
async def my_wallets(message: Message):
    lang = db_get_user_language(message.chat.id)
    track = db_get_market_tracking(message.chat.id)

    wallets = db_get_wallets(message.chat.id)
    if not wallets:
        await message.answer(t(lang, "wallets_empty"), reply_markup=main_menu(lang, track))
        return

    kb = InlineKeyboardMarkup(inline_keyboard=[])
    for w in wallets:
        kb.inline_keyboard.append([
            InlineKeyboardButton(
                text=f"{w['external_addr'][:6]}…{w['external_addr'][-4:]}",
                callback_data=f"wallet:{w['id']}",
            )
        ])

    await message.answer(t(lang, "menu_my_wallets") + ":", reply_markup=kb)


@router.callback_query(F.data.startswith("wallet:"))
async def wallet_settings(call: CallbackQuery):
    lang = db_get_user_language(call.message.chat.id)

    wallet_id = int(call.data.split(":")[1])

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=t(lang, "buy"), callback_data=f"mode:{wallet_id}:buy"),
            InlineKeyboardButton(text=t(lang, "sell"), callback_data=f"mode:{wallet_id}:sell"),
            InlineKeyboardButton(text=t(lang, "all"), callback_data=f"mode:{wallet_id}:all"),
        ],
        [
            InlineKeyboardButton(
                text="🗑 " + ({"ru": "Удалить", "zh": "删除", "en": "Delete"}.get(lang, "Delete")),
                callback_data=f"delete:{wallet_id}",
            )
        ],
    ])

    await call.message.answer(t(lang, "wallet_settings") + ":", reply_markup=kb)
    await call.answer()


@router.callback_query(F.data.startswith("mode:"))
async def set_mode(call: CallbackQuery):
    lang = db_get_user_language(call.message.chat.id)

    _, wallet_id, mode = call.data.split(":")
    wallet_id = int(wallet_id)

    if mode == "buy":
        buy, sell = 1, 0
    elif mode == "sell":
        buy, sell = 0, 1
    else:
        buy, sell = 1, 1

    db_update_wallet_mode(wallet_id, buy, sell)
    await call.answer(t(lang, "updated"))


@router.callback_query(F.data.startswith("delete:"))
async def delete_wallet(call: CallbackQuery):
    lang = db_get_user_language(call.message.chat.id)

    wallet_id = int(call.data.split(":")[1])
    db_delete_wallet(wallet_id)
    await call.answer(t(lang, "deleted"))
