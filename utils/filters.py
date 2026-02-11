from aiogram import F
from language import LANGUAGES


def any_lang(key: str):
    """
    Матчит ReplyKeyboard кнопку по ключу перевода для всех языков.
    """
    values = []
    for lang in LANGUAGES:
        if key in LANGUAGES[lang]:
            values.append(LANGUAGES[lang][key])
    return F.text.in_(values)
