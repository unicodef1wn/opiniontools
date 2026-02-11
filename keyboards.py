# keyboards.py

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from language import t
import os

print("USING KEYBOARDS:", os.path.abspath(__file__))

def main_menu(lang: str, track_enabled: bool | None = None) -> ReplyKeyboardMarkup:
    if track_enabled is True:
        track_btn = t(lang, "track_markets_on")
    elif track_enabled is False:
        track_btn = t(lang, "track_markets_off")
    else:
        track_btn = t(lang, "track_markets_on")

    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=t(lang, "menu_my_wallets")),
                KeyboardButton(text=t(lang, "menu_add_wallets")),
            ],
            [
                KeyboardButton(text=t(lang, "menu_hot_markets")),
                KeyboardButton(text=t(lang, "menu_stats")),
            ],
            [
                KeyboardButton(text=t(lang, "menu_language")),
            ],
            [
                KeyboardButton(text=track_btn),
            ],
        ],
        resize_keyboard=True,
    )


def track_mode_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=t(lang, "buy")),
                KeyboardButton(text=t(lang, "sell")),
                KeyboardButton(text=t(lang, "all")),
            ]
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def language_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="English 🇬🇧"),
                KeyboardButton(text="Русский 🇷🇺"),
                KeyboardButton(text="中文 🇨🇳"),
            ],
            [
                KeyboardButton(text="⬅️ Back"),
            ],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
