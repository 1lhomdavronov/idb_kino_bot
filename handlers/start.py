# handlers/start.py
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

import config
from database import db

router = Router()

def force_sub_keyboard():
    builder = InlineKeyboardBuilder()
    for ch in config.FORCE_SUB_CHANNELS:
        builder.button(text=ch['name'], url=ch['link'])
    builder.button(text="✅ Obuna bo'ldim", callback_data="check_sub")
    builder.adjust(1)
    return builder.as_markup()

def main_menu():
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Guruhga qo'shish", url=config.GROUP_LINK)
    builder.button(text="🔗 Referal havola", callback_data="referral")
    builder.button(text="⭐ Premium", callback_data="premium_info")
    builder.button(text="ℹ️ Yordam", callback_data="help")
    builder.adjust(2, 2)
    return builder.as_markup()

async def check_subscription(bot, user_id: int) -> bool:
    for ch in config.FORCE_SUB_CHANNELS:
        try:
            member = await bot.get_chat_member(ch['id'], user_id)
            if member.status in ['left', 'kicked', 'banned']:
                return False
        except:
            return False
    return True


@router.message(Command("start"))
async def start_cmd(message: Message, bot):
    user = message.from_user
    
    if db.is_banned(user.id):
        ban = db.get_ban_info(user.id)
        await message.answer(
            f"🚫 <b>Siz bloklangansiz!</b>\n\nSabab: {ban['reason'] if ban else 'Nomalum'}\n\n/report - report yuborish",
            parse_mode="HTML"
        )
        return
    
    args = message.text.split()
    ref = args[1] if len(args) > 1 else None
    
    db.add_user(user.id, user.first_name, user.username, ref)
    
    if ref and ref.isdigit() and int(ref) != user.id:
        reward = db.add_referral(int(ref), user.id)
        if reward:
            try:
                await bot.send_message(int(ref), f"🎁 Referal mukofotingiz: {reward} kun premium!")
            except:
                pass
    
    if not await check_subscription(bot, user.id):
        await message.answer(
            f"👋 <b>Assalomu alaykum, {user.first_name}!</b>\n\n"
            "⚠️ Botdan foydalanish uchun kanalga obuna bo'ling!",
            reply_markup=force_sub_keyboard(),
            parse_mode="HTML"
        )
        return
    
    prem = "⭐ Premium" if db.is_premium(user.id) else "🆓 Oddiy"
    
    welcome = f"""👋 <b>Assalomu alaykum, {user.first_name}!</b>

📥 Bot orqali yuklab olishingiz mumkin:

• 📷 Instagram - post, reel, IGTV, story
• 🎵 TikTok - suv belgisiz
• ▶️ YouTube - format tanlash bilan
• 💬 Facebook - video, reels
• ✖️ Twitter/X - video, GIF
• 📌 Pinterest - rasm va video
• 👻 Snapchat - video
• ❤️ Likee - video
• 🧵 Threads - video, rasm
• 💬 VK - video
• 💬 Reddit - video, rasm

👤 Holat: {prem}

⚡ <b>Havola yuboring!</b>"""

    await message.answer(welcome, reply_markup=main_menu(), parse_mode="HTML")


@router.callback_query(F.data == "check_sub")
async def check_sub_cb(callback: CallbackQuery, bot):
    user = callback.from_user
    if await check_subscription(bot, user.id):
        await callback.message.delete()
        prem = "⭐ Premium" if db.is_premium(user.id) else "🆓 Oddiy"
        await callback.message.answer(
            f"✅ <b>Obuna tasdiqlandi!</b>\n\n👤 Holat: {prem}\n\nHavola yuboring!",
            reply_markup=main_menu(),
            parse_mode="HTML"
        )
    else:
        await callback.answer("❌ Hali obuna bo'lmagansiz!", show_alert=True)