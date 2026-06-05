# keyboards/reply.py
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.types import KeyboardButton
import config


def main_reply(language: str = "uz") -> ReplyKeyboardBuilder:
    """Asosiy reply keyboard"""
    texts = config.REPLY_TEXTS.get(language, config.REPLY_TEXTS["uz"])
    
    builder = ReplyKeyboardBuilder()
    for text in texts.values():
        builder.add(KeyboardButton(text=text))
    builder.adjust(2, 2)
    
    return builder.as_markup(resize_keyboard=True)


def admin_reply() -> ReplyKeyboardBuilder:
    """Admin reply keyboard"""
    builder = ReplyKeyboardBuilder()
    
    buttons = [
        "📊 Dashboard",
        "👥 Foydalanuvchilar",
        "⭐ Premium",
        "📢 Reklama",
        "📋 Loglar",
        "⚙️ Sozlamalar",
        "🔙 Oddiy rejim"
    ]
    
    for text in buttons:
        builder.add(KeyboardButton(text=text))
    builder.adjust(3, 3, 1)
    
    return builder.as_markup(resize_keyboard=True)


def cancel_keyboard() -> ReplyKeyboardBuilder:
    """Bekor qilish tugmasi"""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="❌ Bekor qilish"))
    return builder.as_markup(resize_keyboard=True)


def yes_no_keyboard() -> ReplyKeyboardBuilder:
    """Ha/Yo'q tugmalari"""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="✅ Ha"))
    builder.add(KeyboardButton(text="❌ Yo'q"))
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


def contact_keyboard() -> ReplyKeyboardBuilder:
    """Kontakt yuborish tugmasi"""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="📱 Kontakt yuborish", request_contact=True))
    return builder.as_markup(resize_keyboard=True)