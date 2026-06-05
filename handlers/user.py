# handlers/user.py
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

import config
from database import db

router = Router()

HELP_TEXT = (
    "ℹ️ <b>Yordam</b>\n\n"
    "1️⃣ Havola yuboring\n"
    "2️⃣ Yuklash turini tanlang\n"
    "3️⃣ Tayyor faylni oling\n\n"
    "⭐ Premium: kutishsiz yuklash va 1 GB gacha fayl\n"
    "🔗 Referal: do'stlarni taklif qiling\n\n"
    "/profile - Profil\n"
    "/premium - Premium\n"
    "/referral - Referal\n"
    "/stats - Statistika\n"
    "/lang - Til\n"
    "/report - Ban bo'yicha shikoyat"
)

def main_menu():
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Guruhga qo'shish", url=config.GROUP_LINK)
    builder.button(text="🔗 Referal havola", callback_data="referral")
    builder.button(text="⭐ Premium", callback_data="premium_info")
    builder.button(text="ℹ️ Yordam", callback_data="help")
    builder.adjust(2, 2)
    return builder.as_markup()

def back_btn():
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Orqaga", callback_data="back_to_main")
    return builder.as_markup()


@router.callback_query(F.data == "help")
async def help_cb(callback: CallbackQuery):
    await callback.message.edit_text(
        HELP_TEXT,
        reply_markup=back_btn(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(HELP_TEXT, parse_mode="HTML")


@router.callback_query(F.data == "back_to_main")
async def back_main_cb(callback: CallbackQuery):
    await callback.message.edit_text(
        "⚡ <b>Havola yuboring!</b>",
        reply_markup=main_menu(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Command("profile"))
async def profile_cmd(message: Message):
    user = db.get_user(message.from_user.id)
    if not user:
        await message.answer("Xatolik! /start bosing")
        return
    
    prem = "⭐ Premium" if db.is_premium(message.from_user.id) else "🆓 Oddiy"
    if user["premium_until"]:
        prem += f" ({user['premium_until'][:10]} gacha)"
    
    text = f"""👤 <b>Profil</b>

🆔 ID: <code>{user['user_id']}</code>
👤 Username: @{user['username'] or 'N/A'}
🌐 Til: {user['language']}
💎 Holat: {prem}
📥 Yuklashlar: {user['total_downloads']}
📹 Video: {user['video_downloads']}
🎵 Audio: {user['audio_downloads']}
🖼 Rasm: {user['image_downloads']}
🔗 Referallar: {user['referral_count']}
📅 Ro'yxatdan o'tgan: {user['joined_date'][:10]}"""
    
    await message.answer(text, parse_mode="HTML")


@router.message(Command("stats"))
async def stats_cmd(message: Message):
    user = db.get_user(message.from_user.id)
    if not user:
        await message.answer("Xatolik! /start bosing")
        return
    
    text = f"""📊 <b>Statistikangiz:</b>

📹 Video: <b>{user['video_downloads']}</b>
🎵 Audio: <b>{user['audio_downloads']}</b>
🖼 Rasm: <b>{user['image_downloads']}</b>
📦 Jami: <b>{user['total_downloads']}</b>"""
    
    await message.answer(text, parse_mode="HTML")


@router.message(Command("lang"))
async def lang_cmd(message: Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="🇺🇿 O'zbekcha", callback_data="lang_uz")
    builder.button(text="🇷🇺 Русский", callback_data="lang_ru")
    builder.button(text="🇬🇧 English", callback_data="lang_en")
    builder.adjust(3)
    
    await message.answer("🌐 Tilni tanlang:", reply_markup=builder.as_markup())


@router.callback_query(F.data.startswith("lang_"))
async def set_lang(callback: CallbackQuery):
    lang = callback.data.replace("lang_", "")
    db.update_user(callback.from_user.id, language=lang)
    await callback.message.edit_text(f"✅ Til o'zgartirildi: {lang}")
    await callback.answer()


@router.message(Command("report"))
async def report_cmd(message: Message):
    if not db.is_banned(message.from_user.id):
        await message.answer("Siz banlanmagansiz!")
        return

    report_text = message.text.partition(" ")[2].strip()
    if not report_text:
        await message.answer("Shikoyat sababini yozing: /report sabab matni")
        return

    db.add_report(message.from_user.id, report_text)
    await message.answer("📝 Report yuborildi. Adminlar ko'rib chiqadi.")
