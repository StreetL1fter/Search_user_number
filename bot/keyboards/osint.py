from aiogram.types import (
    InlineKeyboardButton, 
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton
)


def get_osint_keyboard() -> ReplyKeyboardMarkup:
    """Главная клавиатура OSINT"""
    buttons = [
        [KeyboardButton(text="📱 По номеру телефона")],
        [KeyboardButton(text="👤 По username")],
        [KeyboardButton(text="📊 Мои запросы")],
        [KeyboardButton(text="❓ Помощь")]
    ]
    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        input_field_placeholder="Выберите действие"
    )
    return keyboard


def get_result_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для результатов"""
    buttons = [
        [InlineKeyboardButton(text="🔄 Новый поиск", callback_data="search_again")],
        [InlineKeyboardButton(text="📥 Экспорт", callback_data="export_report")],
        [InlineKeyboardButton(text="📊 Мои запросы", callback_data="my_history")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)