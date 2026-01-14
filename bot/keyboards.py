from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def create_player_keyboard() -> InlineKeyboardMarkup:
    """
    Создает клавиатуру с кнопками управления плеером.
    """
    keyboard = [
        [
            InlineKeyboardButton("❤️ Нравится", callback_data="like"),
            InlineKeyboardButton("👎 Не нравится", callback_data="dislike")
        ],
        [
            InlineKeyboardButton("➡️ Дальше", callback_data="next")
        ]
    ]
    
    return InlineKeyboardMarkup(keyboard)