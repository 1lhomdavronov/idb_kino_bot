# handlers/referral.py
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

import config
from database import db

router = Router()

def back_btn():
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Orqaga", callback_data="back_to_main")
    return builder.as_markup()


@router.callback_query(F.data == "referral")
async def referral_cb(callback: CallbackQuery):
    user = callback.from_user
    link = f"https://t.me/{config.BOT_USERNAME[1:]}?start={user.id}"
    u = db.get_user(user.id)
    refs = u["referral_count"] if u else 0
    
    await callback.message.edit_text(
        f"🔗 <b>Referal havola:</b>\n\n<code>{link}</code>\n\n"
        f"👥 Taklif qilingan: <b>{refs}</b> ta\n\n"
        f"5 ta = 7 kun premium | 10 ta = 30 kun premium",
        reply_markup=back_btn(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Command("referral"))
async def referral_cmd(message: Message):
    user = message.from_user
    link = f"https://t.me/{config.BOT_USERNAME[1:]}?start={user.id}"
    u = db.get_user(user.id)
    refs = u["referral_count"] if u else 0
    
    await message.answer(
        f"🔗 <b>Referal havola:</b>\n\n<code>{link}</code>\n\n"
        f"👥 Taklif qilingan: <b>{refs}</b>\n"
        f"5 ta = 7 kun premium\n10 ta = 30 kun premium",
        parse_mode="HTML"
    )