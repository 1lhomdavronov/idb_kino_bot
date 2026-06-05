# handlers/premium.py
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, PhotoSize, Document
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime

import config
from database import db

router = Router()


class PremiumPaymentState(StatesGroup):
    waiting_for_check = State()


def back_btn():
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Orqaga", callback_data="back_to_main")
    return builder.as_markup()


def premium_plan_kb():
    builder = InlineKeyboardBuilder()
    for plan, info in config.PREMIUM_PRICES.items():
        price = db.get_premium_price(plan)
        builder.button(text=f"⭐ {info['name']} - {price:,} so'm", callback_data=f"select_premium_{plan}")
    builder.button(text="🔙 Orqaga", callback_data="back_to_main")
    builder.adjust(1)
    return builder.as_markup()


def premium_approve_kb(req_id: int):
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Tasdiqlash", callback_data=f"approve_prem_{req_id}")
    builder.button(text="❌ Rad etish", callback_data=f"reject_prem_{req_id}")
    builder.adjust(2)
    return builder.as_markup()


@router.callback_query(F.data == "premium_info")
async def premium_info_cb(callback: CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.button(text="💳 Premium olish", callback_data="buy_premium")
    builder.button(text="🔙 Orqaga", callback_data="back_to_main")
    
    await callback.message.edit_text(
        "⭐ <b>Premium afzalliklari:</b>\n\n• ⚡ Kutishsiz yuklash\n• 📏 1 GB gacha fayl\n• 🎯 Tezkor yuklash\n• 🔄 Cheksiz yuklash",
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "buy_premium")
async def buy_premium_cb(callback: CallbackQuery):
    await callback.message.edit_text(
        "⭐ <b>Premium tarifni tanlang:</b>",
        reply_markup=premium_plan_kb(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("select_premium_"))
async def select_premium_cb(callback: CallbackQuery):
    plan = callback.data.replace("select_premium_", "")
    info = config.PREMIUM_PRICES.get(plan)
    if not info:
        await callback.answer("Xatolik!", show_alert=True)
        return
    
    card_num = db.get_setting("card_number", config.CARD_NUMBER)
    card_owner = db.get_setting("card_owner", config.CARD_OWNER)
    card_type = db.get_setting("card_type", config.CARD_TYPE)
    price = db.get_premium_price(plan)
    
    text = f"""💎 <b>PREMIUM OBUNA BO'LISH</b>

📋 <b>Buyurtma:</b> {info['name']} premium
💰 <b>To'lov summasi:</b> {price:,} so'm

💳 <b>TO'LOV MA'LUMOTLARI:</b>
┌─────────────────────────┐
│ Karta: {card_num} │
│ Oluvchi: {card_owner} │
│ Karta: {card_type} │
└─────────────────────────┘

⚠️ To'lovdan so'ng chekni shu yerga yuboring.
Admin 24 soat ichida tasdiqlaydi."""
    
    db.add_premium_request(callback.from_user.id, plan, price)
    
    builder = InlineKeyboardBuilder()
    builder.button(text="📸 Chek yuborish", callback_data="send_payment_check")
    builder.button(text="🔙 Orqaga", callback_data="premium_info")
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "send_payment_check")
async def send_check_prompt(callback: CallbackQuery, state: FSMContext):
    """To'lov chekini yuborish uchun so'rash"""
    await callback.message.answer(
        "📸 <b>To'lov chekini yuboring</b>\n\n"
        "Chek rasm yoki skrinshot ko'rinishida bo'lishi kerak.\n"
        "Adminlar 24 soat ichida tekshiradi.\n\n"
        "❌ Bekor qilish uchun /cancel",
        parse_mode="HTML"
    )
    await state.set_state(PremiumPaymentState.waiting_for_check)
    await callback.answer()


@router.message(PremiumPaymentState.waiting_for_check, F.photo | F.document)
async def receive_payment_check(message: Message, state: FSMContext, bot):
    """To'lov chekini qabul qilish va adminlarga yuborish"""
    user = message.from_user
    
    # Eng oxirgi pending so'rovni topish
    pending_requests = db.get_pending_premium_requests()
    user_request = None
    for req in pending_requests:
        if req["user_id"] == user.id:
            user_request = req
            break
    
    if not user_request:
        await message.answer(
            "❌ Avval premium buyurtma qiling!\n/premium - buyurtma qilish",
            parse_mode="HTML"
        )
        await state.clear()
        return
    
    plan_name = config.PREMIUM_PRICES.get(user_request["plan"], {}).get("name", user_request["plan"])
    amount = user_request["amount"]
    
    caption = f"""📸 <b>YANGI TO'LOV CHEKI</b>

👤 <b>Foydalanuvchi:</b> {user.first_name}
🆔 <b>ID:</b> <code>{user.id}</code>
📱 <b>Username:</b> @{user.username or 'N/A'}
📦 <b>Tarif:</b> {plan_name}
💰 <b>Summa:</b> {amount:,} so'm
📅 <b>Sana:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}

📋 <b>So'rov ID:</b> #{user_request['id']}"""
    
    # Super adminga yuborish
    try:
        if message.photo:
            await bot.send_photo(
                config.SUPER_ADMIN_ID,
                message.photo[-1].file_id,
                caption=caption,
                reply_markup=premium_approve_kb(user_request['id']),
                parse_mode="HTML"
            )
        elif message.document:
            await bot.send_document(
                config.SUPER_ADMIN_ID,
                message.document.file_id,
                caption=caption,
                reply_markup=premium_approve_kb(user_request['id']),
                parse_mode="HTML"
            )
    except Exception as e:
        pass
    
    # Barcha adminlarga yuborish
    admins = db.get_all_admins()
    for admin in admins:
        if admin["admin_id"] == config.SUPER_ADMIN_ID:
            continue
        try:
            if message.photo:
                await bot.send_photo(
                    admin["admin_id"],
                    message.photo[-1].file_id,
                    caption=caption,
                    reply_markup=premium_approve_kb(user_request['id']),
                    parse_mode="HTML"
                )
            elif message.document:
                await bot.send_document(
                    admin["admin_id"],
                    message.document.file_id,
                    caption=caption,
                    reply_markup=premium_approve_kb(user_request['id']),
                    parse_mode="HTML"
                )
        except Exception as e:
            pass
    
    await message.answer(
        "✅ <b>To'lov cheki qabul qilindi!</b>\n\n"
        "Adminlar 24 soat ichida tekshiradi.\n"
        "Tasdiqlangandan so'ng premium aktivlashtiriladi.\n\n"
        "📋 Holatni tekshirish: /premium",
        parse_mode="HTML"
    )
    
    await state.clear()


@router.message(PremiumPaymentState.waiting_for_check)
async def invalid_check(message: Message, state: FSMContext):
    """Noto'g'ri formatdagi chek"""
    await message.answer(
        "❌ Iltimos, rasm yoki fayl yuboring!\nBekor qilish: /cancel",
        parse_mode="HTML"
    )


@router.message(Command("cancel"))
async def cancel_payment(message: Message, state: FSMContext):
    """To'lovni bekor qilish"""
    current_state = await state.get_state()
    if current_state:
        await state.clear()
        await message.answer("❌ Bekor qilindi.", parse_mode="HTML")


@router.message(Command("premium"))
async def premium_cmd(message: Message):
    prem = db.is_premium(message.from_user.id)
    
    if prem:
        user = db.get_user(message.from_user.id)
        until = user["premium_until"][:10] if user and user["premium_until"] else "Nomalum"
        await message.answer(f"⭐ Premium holati: <b>Faol</b>\n📅 Tugash sanasi: {until}", parse_mode="HTML")
        return
    
    card = db.get_setting("card_number", config.CARD_NUMBER)
    owner = db.get_setting("card_owner", config.CARD_OWNER)
    ctype = db.get_setting("card_type", config.CARD_TYPE)
    tariffs = "\n".join(
        f"{info['name']} = {db.get_premium_price(plan):,} so'm"
        for plan, info in config.PREMIUM_PRICES.items()
    )
    
    text = f"""⭐ <b>Premium imkoniyatlari:</b>

• ⚡ Kutishsiz yuklash
• 📏 1 GB gacha fayl
• 🔄 Cheksiz yuklash

💳 To'lov:
Karta: <code>{card}</code>
Oluvchi: <b>{owner}</b>
Turi: <b>{ctype}</b>

Tariflar:
{tariffs}"""
    
    builder = InlineKeyboardBuilder()
    builder.button(text="💳 Premium olish", callback_data="buy_premium")
    
    await message.answer(text, reply_markup=builder.as_markup(), parse_mode="HTML")
