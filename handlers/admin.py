# handlers/admin.py
import os
import shutil
import asyncio
from datetime import datetime, timedelta

from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder

import config
from database import db

router = Router()

class AdminStates(StatesGroup):
    waiting_broadcast = State()
    waiting_ad_text = State()
    waiting_ad_duration = State()
    waiting_ad_interval = State()
    waiting_ad_max_shows = State()
    waiting_premium_id = State()
    waiting_remove_premium_id = State()
    waiting_premium_price = State()
    waiting_ban_reason = State()
    waiting_search = State()
    waiting_setting = State()
    waiting_card = State()
    waiting_card_owner = State()
    waiting_add_admin_id = State()

def admin_panel():
    builder = InlineKeyboardBuilder()
    builder.button(text="📊 Dashboard", callback_data="admin_dashboard")
    builder.button(text="👥 Foydalanuvchilar", callback_data="admin_users_list")
    builder.button(text="⭐ Premium panel", callback_data="admin_premium_panel")
    builder.button(text="📢 Reklama panel", callback_data="admin_ad_panel")
    builder.button(text="📋 Loglar", callback_data="admin_logs_menu")
    builder.button(text="💾 Backup", callback_data="admin_backup_menu")
    builder.button(text="⚙️ Sozlamalar", callback_data="admin_settings")
    builder.button(text="👨‍💼 Adminlar", callback_data="admin_manage")
    builder.button(text="🔙 Yopish", callback_data="close_admin")
    builder.adjust(2, 2, 2, 2, 1)
    return builder.as_markup()

def back_btn():
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Orqaga", callback_data="admin_back")
    return builder.as_markup()

def is_admin(user_id: int) -> bool:
    return db.is_admin(user_id)


# ============ ADMIN KIRISH ============
@router.message(Command("admin"))
async def admin_cmd(message: Message):
    if not is_admin(message.from_user.id): return
    try: await message.delete()
    except: pass
    await message.answer("🔐 <b>Admin Panel</b>", reply_markup=admin_panel(), parse_mode="HTML")

@router.callback_query(F.data == "close_admin")
async def close_admin(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    await callback.message.delete()
    await callback.answer("Panel yopildi")

@router.callback_query(F.data == "admin_back")
async def admin_back(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    await callback.message.edit_text("🔐 <b>Admin Panel</b>", reply_markup=admin_panel(), parse_mode="HTML")
    await callback.answer()

# ============ DASHBOARD ============
@router.callback_query(F.data == "admin_dashboard")
async def dashboard(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    stats = db.get_dashboard_stats()
    text = f"""📊 <b>Dashboard</b>
👥 Jami: <b>{stats['total_users']}</b>
🆕 Bugun: <b>{stats['today_users']}</b>
⭐ Premium: <b>{stats['premium_users']}</b>
🚫 Ban: <b>{stats['banned_users']}</b>
📹 Video: <b>{stats['video_count']}</b>
🎵 Audio: <b>{stats['audio_count']}</b>
🖼 Rasm: <b>{stats['image_count']}</b>
📦 Jami: <b>{stats['total_downloads']}</b>
🔗 Referal: <b>{stats['referral_count']}</b>"""
    builder = InlineKeyboardBuilder()
    builder.button(text="🔄 Yangilash", callback_data="admin_dashboard")
    builder.button(text="🔙 Orqaga", callback_data="admin_back")
    builder.adjust(1)
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

# ============ BROADCAST ============
@router.message(Command("broadcast"))
async def broadcast_cmd(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    try: await message.delete()
    except: pass
    await message.answer("📨 Reklama xabarini yozing (/cancel - bekor):")
    await state.set_state(AdminStates.waiting_broadcast)

@router.message(Command("cancel"))
async def cancel_cmd(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Bekor qilindi")

@router.message(AdminStates.waiting_broadcast)
async def broadcast_send(message: Message, state: FSMContext, bot):
    if not is_admin(message.from_user.id): return
    users = db.get_all_users()
    sent, failed = 0, 0
    status = await message.answer("⏳ Yuborilmoqda...")
    for u in users:
        try:
            await bot.send_message(u["user_id"], message.text, parse_mode="HTML")
            sent += 1
            await asyncio.sleep(0.05)
        except: failed += 1
    await status.edit_text(f"✅ Yuborildi: {sent}\n❌ Xatolik: {failed}", parse_mode="HTML")
    db.add_admin_action(message.from_user.id, "broadcast", f"Sent: {sent}")
    await state.clear()

# ============ PREMIUM PANEL ============
@router.callback_query(F.data == "admin_premium_panel")
async def premium_panel(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    builder = InlineKeyboardBuilder()
    builder.button(text="📋 So'rovlar", callback_data="admin_premium_requests")
    builder.button(text="⭐ Premium berish", callback_data="admin_give_premium_manual")
    builder.button(text="❌ Premium olish", callback_data="admin_remove_premium_manual")
    builder.button(text="💰 Narx o'zgartirish", callback_data="admin_edit_premium_price")
    builder.button(text="💳 Karta o'zgartirish", callback_data="admin_edit_card")
    builder.button(text="🔙 Orqaga", callback_data="admin_back")
    builder.adjust(2, 2, 1, 1)
    await callback.message.edit_text(f"⭐ <b>Premium Panel</b>\n\nPremium: <b>{db.count_premium_users()}</b>", reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin_edit_premium_price")
async def edit_premium_price(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    builder = InlineKeyboardBuilder()
    text = "💰 <b>Premium narxlari:</b>\n\n"
    for plan, info in config.PREMIUM_PRICES.items():
        price = db.get_premium_price(plan)
        text += f"• {info['name']}: <b>{price:,}</b> so'm\n"
        builder.button(text=f"{info['name']} narxi", callback_data=f"edit_premium_price_{plan}")
    builder.button(text="🔙 Orqaga", callback_data="admin_premium_panel")
    builder.adjust(1)
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("edit_premium_price_"))
async def ask_premium_price(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    plan = callback.data.replace("edit_premium_price_", "")
    if plan not in config.PREMIUM_PRICES:
        await callback.answer("Tarif topilmadi!", show_alert=True)
        return
    await state.update_data(price_plan=plan)
    await callback.message.edit_text(
        f"{config.PREMIUM_PRICES[plan]['name']} uchun yangi narxni so'mda yozing:",
        reply_markup=back_btn(),
    )
    await state.set_state(AdminStates.waiting_premium_price)
    await callback.answer()


@router.message(AdminStates.waiting_premium_price)
async def save_premium_price(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    data = await state.get_data()
    plan = data.get("price_plan")
    try:
        price = int(message.text.replace(" ", "").replace(",", "").strip())
        if price <= 0:
            raise ValueError
        db.set_premium_price(plan, price)
        db.add_admin_action(message.from_user.id, "premium_price_changed", f"{plan}: {price}")
        await message.answer(f"✅ Narx saqlandi: {price:,} so'm")
    except Exception:
        await message.answer("❌ Narx noto'g'ri. Faqat musbat raqam yozing.")
    await state.clear()

@router.callback_query(F.data == "admin_premium_requests")
async def premium_requests(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    reqs = db.get_pending_premium_requests()
    if not reqs:
        await callback.message.edit_text("📋 So'rovlar yo'q", reply_markup=back_btn())
        await callback.answer()
        return
    for req in reqs[:5]:
        user = db.get_user(req["user_id"])
        uname = f"@{user['username']}" if user and user['username'] else req['user_id']
        builder = InlineKeyboardBuilder()
        builder.button(text="✅ Tasdiqlash", callback_data=f"approve_prem_{req['id']}")
        builder.button(text="❌ Rad etish", callback_data=f"reject_prem_{req['id']}")
        builder.adjust(2)
        await callback.message.answer(f"📋 #{req['id']}\n👤 {uname}\n📦 {req['plan']}\n💰 {req['amount']:,} so'm", reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data.startswith("approve_prem_"))
async def approve_prem(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    req_id = int(callback.data.split("_")[-1])
    req = db.get_premium_request(req_id)
    if req and req["status"] == "pending":
        db.process_premium_request(req_id, "approved", callback.from_user.id)
        days = config.PREMIUM_PRICES.get(req["plan"], {}).get("days", 30)
        db.give_premium(req["user_id"], days)
        db.add_admin_action(callback.from_user.id, "premium_approved", f"Req #{req_id}")
        try:
            await callback.message.edit_caption(caption=f"{callback.message.caption}\n\n✅ TASDIQLANDI ({callback.from_user.first_name})", parse_mode="HTML")
        except:
            try: await callback.message.edit_text(f"✅ #{req_id} tasdiqlandi!")
            except: await callback.message.answer(f"✅ #{req_id} tasdiqlandi!")
        try: await callback.bot.send_message(req["user_id"], f"✅ Premium tasdiqlandi! {days} kun.")
        except: pass
    await callback.answer("✅ Tasdiqlandi!")

@router.callback_query(F.data.startswith("reject_prem_"))
async def reject_prem(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    req_id = int(callback.data.split("_")[-1])
    req = db.get_premium_request(req_id)
    if req and req["status"] == "pending":
        db.process_premium_request(req_id, "rejected", callback.from_user.id)
        try:
            await callback.message.edit_caption(caption=f"{callback.message.caption}\n\n❌ RAD ETILDI ({callback.from_user.first_name})", parse_mode="HTML")
        except:
            try: await callback.message.edit_text(f"❌ #{req_id} rad etildi!")
            except: await callback.message.answer(f"❌ #{req_id} rad etildi!")
        try: await callback.bot.send_message(req["user_id"], "❌ Premium rad etildi.")
        except: pass
    await callback.answer("❌ Rad etildi!")

@router.callback_query(F.data == "admin_give_premium_manual")
async def give_prem_manual(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.edit_text("Premium berish uchun ID yozing:", reply_markup=back_btn())
    await state.set_state(AdminStates.waiting_premium_id)
    await callback.answer()

@router.message(AdminStates.waiting_premium_id)
async def process_give_prem(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    try:
        uid = int(message.text.strip())
        db.give_premium(uid, 30)
        await message.answer(f"✅ {uid} ga 30 kun premium berildi!")
    except: await message.answer("❌ Noto'g'ri ID!")
    await state.clear()

@router.callback_query(F.data == "admin_remove_premium_manual")
async def remove_prem_manual(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.edit_text("Premium olish uchun ID yozing:", reply_markup=back_btn())
    await state.set_state(AdminStates.waiting_remove_premium_id)
    await callback.answer()

@router.message(AdminStates.waiting_remove_premium_id)
async def process_remove_prem(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    try:
        uid = int(message.text.strip())
        db.remove_premium(uid)
        await message.answer(f"✅ {uid} dan premium olindi!")
    except: await message.answer("❌ Noto'g'ri ID!")
    await state.clear()

# ============ KARTA ============
@router.callback_query(F.data == "admin_edit_card")
async def edit_card(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    card = db.get_setting("card_number")
    owner = db.get_setting("card_owner")
    ctype = db.get_setting("card_type")
    builder = InlineKeyboardBuilder()
    builder.button(text="✏️ Karta raqami", callback_data="edit_card_number")
    builder.button(text="✏️ Oluvchi", callback_data="edit_card_owner")
    builder.button(text="✏️ Karta turi", callback_data="edit_card_type")
    builder.button(text="🔙 Orqaga", callback_data="admin_premium_panel")
    builder.adjust(1)
    await callback.message.edit_text(f"💳 <b>Karta:</b>\n\nRaqam: <code>{card}</code>\nOluvchi: <b>{owner}</b>\nTuri: <b>{ctype}</b>", reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "edit_card_number")
async def edit_card_num(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.edit_text("Yangi karta raqamini yozing:", reply_markup=back_btn())
    await state.set_state(AdminStates.waiting_card)
    await callback.answer()

@router.message(AdminStates.waiting_card)
async def save_card_num(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    db.set_setting("card_number", message.text.strip())
    await message.answer("✅ Saqlandi!")
    await state.clear()

@router.callback_query(F.data == "edit_card_owner")
async def edit_card_own(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.edit_text("Yangi oluvchi ismini yozing:", reply_markup=back_btn())
    await state.set_state(AdminStates.waiting_card_owner)
    await callback.answer()

@router.message(AdminStates.waiting_card_owner)
async def save_card_own(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    db.set_setting("card_owner", message.text.strip())
    await message.answer("✅ Saqlandi!")
    await state.clear()

@router.callback_query(F.data == "edit_card_type")
async def edit_card_tp(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    builder = InlineKeyboardBuilder()
    for t in ["Humo", "UzCard", "Visa", "MasterCard"]:
        builder.button(text=t, callback_data=f"set_card_type_{t}")
    builder.button(text="🔙 Orqaga", callback_data="admin_edit_card")
    builder.adjust(2)
    await callback.message.edit_text("Karta turini tanlang:", reply_markup=builder.as_markup())
    await callback.answer()

@router.callback_query(F.data.startswith("set_card_type_"))
async def save_card_tp(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    ctype = callback.data.replace("set_card_type_", "")
    db.set_setting("card_type", ctype)
    await callback.message.edit_text(f"✅ Karta turi: <b>{ctype}</b>", reply_markup=back_btn(), parse_mode="HTML")
    await callback.answer()

# ============ REKLAMA PANEL ============
@router.callback_query(F.data == "admin_ad_panel")
async def ad_panel(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Yangi reklama", callback_data="admin_new_ad")
    builder.button(text="📊 Statistikasi", callback_data="admin_ad_stats")
    builder.button(text="❌ O'chirish", callback_data="admin_delete_ad")
    builder.button(text="🔙 Orqaga", callback_data="admin_back")
    builder.adjust(2, 2)
    ads = db.get_all_ads()
    await callback.message.edit_text(f"📢 <b>Reklama Panel</b>\n\nJami: <b>{len(ads)}</b>", reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "admin_new_ad")
async def new_ad(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    builder = InlineKeyboardBuilder()
    builder.button(text="⏰ Vaqtli", callback_data="ad_type_timed")
    builder.button(text="🔄 Intervalli", callback_data="ad_type_interval")
    builder.button(text="📌 Doimiy", callback_data="ad_type_permanent")
    builder.button(text="📝 Matnli", callback_data="ad_type_text")
    builder.button(text="1️⃣ Bir martalik", callback_data="ad_type_once")
    builder.button(text="🔙 Orqaga", callback_data="admin_ad_panel")
    builder.adjust(2, 2, 2)
    await callback.message.edit_text("Reklama turi:", reply_markup=builder.as_markup())
    await callback.answer()

@router.callback_query(F.data.startswith("ad_type_"))
async def ad_type(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    ad_type = callback.data.replace("ad_type_", "")
    await state.update_data(ad_type=ad_type)
    await callback.message.edit_text(f"Reklama turi: <b>{ad_type}</b>\n\nMatnni yozing:", reply_markup=back_btn(), parse_mode="HTML")
    await state.set_state(AdminStates.waiting_ad_text)
    await callback.answer()

@router.message(AdminStates.waiting_ad_text)
async def ad_text(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    await state.update_data(text=message.text)
    data = await state.get_data()
    ad_type = data.get("ad_type")
    if ad_type == "timed":
        builder = InlineKeyboardBuilder()
        builder.button(text="24 soat", callback_data="ad_dur_24h")
        builder.button(text="3 kun", callback_data="ad_dur_3d")
        builder.button(text="7 kun", callback_data="ad_dur_7d")
        builder.button(text="🔙", callback_data="admin_ad_panel")
        builder.adjust(3, 1)
        await message.answer("Davomiylik:", reply_markup=builder.as_markup())
        await state.set_state(AdminStates.waiting_ad_duration)
    elif ad_type == "interval":
        builder = InlineKeyboardBuilder()
        builder.button(text="Har 5 ta", callback_data="ad_int_5")
        builder.button(text="Har 10 ta", callback_data="ad_int_10")
        builder.button(text="Har 20 ta", callback_data="ad_int_20")
        builder.adjust(3)
        await message.answer("Oraliq:", reply_markup=builder.as_markup())
        await state.set_state(AdminStates.waiting_ad_interval)
    else:
        db.add_ad(message.text, ad_type, 5, None, None, None, message.from_user.id)
        db.add_admin_action(message.from_user.id, "ad_created", ad_type)
        await message.answer(f"✅ {ad_type} reklama qo'shildi!")
        await state.clear()

@router.callback_query(F.data.startswith("ad_dur_"))
async def ad_dur(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    dur = callback.data.replace("ad_dur_", "")
    hours = {"24h": 24, "3d": 72, "7d": 168}.get(dur, 24)
    data = await state.get_data()
    end_date = (datetime.now() + timedelta(hours=hours)).isoformat()
    db.add_ad(data["text"], data["ad_type"], 5, None, None, end_date, callback.from_user.id)
    await callback.message.edit_text("✅ Reklama qo'shildi!", reply_markup=back_btn())
    await state.clear()
    await callback.answer()

@router.callback_query(F.data.startswith("ad_int_"))
async def ad_int(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    interval = int(callback.data.replace("ad_int_", ""))
    await state.update_data(interval=interval)
    await callback.message.edit_text("Nechta marta ko'rsatilsin? (0 = cheksiz):", reply_markup=back_btn())
    await state.set_state(AdminStates.waiting_ad_max_shows)
    await callback.answer()

@router.message(AdminStates.waiting_ad_max_shows)
async def ad_max(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    try:
        max_s = int(message.text.strip())
        if max_s == 0: max_s = None
        data = await state.get_data()
        db.add_ad(data["text"], data["ad_type"], data.get("interval", 5), max_s, None, None, message.from_user.id)
        await message.answer("✅ Intervalli reklama qo'shildi!")
    except: await message.answer("❌ Noto'g'ri!")
    await state.clear()

@router.callback_query(F.data == "admin_ad_stats")
async def ad_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    ads = db.get_all_ads()
    if not ads:
        await callback.message.edit_text("📊 Reklamalar yo'q", reply_markup=back_btn())
        await callback.answer()
        return
    text = "📊 <b>Statistika:</b>\n\n"
    for ad in ads[:10]:
        s = "🟢" if ad["is_active"] else "🔴"
        text += f"{s} #{ad['id']} | {ad['type']} | Ko'rildi: {ad['show_count']}\n"
    await callback.message.edit_text(text, reply_markup=back_btn(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "admin_delete_ad")
async def del_ad(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    ads = db.get_all_ads()
    builder = InlineKeyboardBuilder()
    for ad in ads[:10]:
        builder.button(text=f"❌ #{ad['id']} - {ad['type']}", callback_data=f"del_ad_{ad['id']}")
    builder.button(text="🔙 Orqaga", callback_data="admin_ad_panel")
    builder.adjust(1)
    await callback.message.edit_text("O'chirish:", reply_markup=builder.as_markup())
    await callback.answer()

@router.callback_query(F.data.startswith("del_ad_"))
async def confirm_del_ad(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    ad_id = int(callback.data.replace("del_ad_", ""))
    db.deactivate_ad(ad_id)
    await callback.message.edit_text(f"✅ #{ad_id} o'chirildi!", reply_markup=back_btn())
    await callback.answer()

# ============ BACKUP ============
@router.callback_query(F.data == "admin_backup_menu")
async def backup_menu(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    builder = InlineKeyboardBuilder()
    builder.button(text="💾 Backup olish", callback_data="create_backup")
    builder.button(text="📋 Ro'yxat", callback_data="backup_list")
    builder.button(text="🔙 Orqaga", callback_data="admin_back")
    builder.adjust(2, 1)
    await callback.message.edit_text("💾 <b>Backup</b>", reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "create_backup")
async def create_backup(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    os.makedirs(config.BACKUP_FOLDER, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"backup_{ts}.db"
    fpath = os.path.join(config.BACKUP_FOLDER, fname)
    shutil.copy2(config.DATABASE_PATH, fpath)
    db.add_backup(fname, os.path.getsize(fpath), callback.from_user.id)
    await callback.message.edit_text(f"✅ Backup olindi: <b>{fname}</b>", reply_markup=back_btn(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "backup_list")
async def backup_list(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    backups = db.get_backups()
    if not backups:
        await callback.message.edit_text("Backuplar yo'q", reply_markup=back_btn())
        await callback.answer()
        return
    text = "📋 <b>Backuplar:</b>\n\n"
    for b in backups[:10]:
        text += f"• {b['filename']} ({b['size']/1024:.0f} KB) - {b['created_date'][:16]}\n"
    await callback.message.edit_text(text, reply_markup=back_btn(), parse_mode="HTML")
    await callback.answer()

# ============ USERS ============
@router.callback_query(F.data == "admin_users_list")
async def users_list(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    users = db.get_all_users()
    text = f"👥 <b>Foydalanuvchilar ({len(users)}):</b>\n\n"
    for u in users[:20]:
        p = "⭐" if u["is_premium"] else ""
        b = "🚫" if u["is_banned"] else ""
        text += f"• {u['first_name']} (@{u['username'] or 'N/A'}) {p}{b}\n"
    builder = InlineKeyboardBuilder()
    builder.button(text="🔍 Qidirish", callback_data="admin_search_user")
    builder.button(text="🔙 Orqaga", callback_data="admin_back")
    builder.adjust(1)
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "admin_search_user")
async def search_user(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.edit_text("ID yoki username yozing:", reply_markup=back_btn())
    await state.set_state(AdminStates.waiting_search)
    await callback.answer()

@router.message(AdminStates.waiting_search)
async def search_result(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    q = message.text.strip()
    users = db.get_all_users()
    found = None
    for u in users:
        if str(u["user_id"]) == q or (u["username"] and q.lower() in u["username"].lower()):
            found = u
            break
    if found:
        builder = InlineKeyboardBuilder()
        if found["is_banned"]: builder.button(text="✅ Unban", callback_data=f"unban_{found['user_id']}")
        else: builder.button(text="🚫 Ban", callback_data=f"ban_{found['user_id']}")
        builder.button(text="🔙 Orqaga", callback_data="admin_users_list")
        builder.adjust(1)
        await message.answer(f"👤 {found['first_name']}\nID: {found['user_id']}\n@{found['username'] or 'N/A'}", reply_markup=builder.as_markup(), parse_mode="HTML")
    else: await message.answer("❌ Topilmadi!")
    await state.clear()

@router.callback_query(F.data.startswith("ban_"))
async def ban_user(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    uid = int(callback.data.replace("ban_", ""))
    await state.update_data(ban_uid=uid)
    await callback.message.edit_text(f"🚫 {uid} uchun ban sababi:", reply_markup=back_btn())
    await state.set_state(AdminStates.waiting_ban_reason)
    await callback.answer()

@router.message(AdminStates.waiting_ban_reason)
async def ban_reason(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    data = await state.get_data()
    uid = data.get("ban_uid")
    db.ban_user(uid, message.from_user.id, message.text.strip())
    db.add_admin_action(message.from_user.id, "ban", f"User {uid}")
    await message.answer(f"✅ {uid} ban qilindi!")
    await state.clear()

@router.callback_query(F.data.startswith("unban_"))
async def unban_user(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    uid = int(callback.data.replace("unban_", ""))
    db.unban_user(uid)
    await callback.message.edit_text(f"✅ {uid} bandan ochildi!", reply_markup=back_btn())
    await callback.answer()

# ============ SETTINGS ============
@router.callback_query(F.data == "admin_settings")
async def settings(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    w = db.get_setting("wait_time", str(config.WAIT_TIME))
    mf = db.get_setting("max_file_size", str(config.MAX_FILE_SIZE))
    builder = InlineKeyboardBuilder()
    builder.button(text="⏳ Kutish vaqti", callback_data="edit_wait")
    builder.button(text="📏 Fayl limiti", callback_data="edit_file_limit")
    builder.button(text="🔙 Orqaga", callback_data="admin_back")
    builder.adjust(1)
    await callback.message.edit_text(f"⚙️ <b>Sozlamalar</b>\n\n⏳ Kutish: {w}s\n📏 Limit: {int(mf)/1048576:.0f} MB", reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "edit_wait")
async def edit_wait(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.edit_text("Yangi kutish vaqtini (soniya) yozing:", reply_markup=back_btn())
    await state.set_state(AdminStates.waiting_setting)
    await state.update_data(setting_key="wait_time")
    await callback.answer()

@router.callback_query(F.data == "edit_file_limit")
async def edit_limit(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.edit_text("Yangi fayl limitini (MB) yozing:", reply_markup=back_btn())
    await state.set_state(AdminStates.waiting_setting)
    await state.update_data(setting_key="max_file_size")
    await callback.answer()

@router.message(AdminStates.waiting_setting)
async def save_setting(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    data = await state.get_data()
    key = data.get("setting_key")
    if key:
        val = message.text.strip()
        if key == "max_file_size": val = str(int(val) * 1048576)
        db.set_setting(key, val)
        await message.answer(f"✅ {key} saqlandi!")
    await state.clear()

# ============ LOGS ============
@router.callback_query(F.data == "admin_logs_menu")
async def logs_menu(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    builder = InlineKeyboardBuilder()
    builder.button(text="📋 Admin Action Log", callback_data="admin_action_logs")
    builder.button(text="❌ Error Log", callback_data="admin_error_logs")
    builder.button(text="📝 Reportlar", callback_data="admin_reports")
    builder.button(text="🔙 Orqaga", callback_data="admin_back")
    builder.adjust(1)
    await callback.message.edit_text("📋 <b>Loglar</b>", reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "admin_action_logs")
async def action_logs(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    logs = db.get_admin_actions(20)
    text = "📋 <b>Admin harakatlari:</b>\n\n"
    for l in logs: text += f"• {l['action']} - {l['date'][:16]}\n"
    await callback.message.edit_text(text or "Loglar yo'q", reply_markup=back_btn(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "admin_error_logs")
async def error_logs(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    logs = db.get_error_logs(20)
    text = "❌ <b>Xatoliklar:</b>\n\n"
    for l in logs: text += f"• {l['error_type']}: {l['error_message'][:50]}\n"
    await callback.message.edit_text(text or "Xatoliklar yo'q", reply_markup=back_btn(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin_reports")
async def reports_list(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    reports = db.get_pending_reports()
    if not reports:
        await callback.message.edit_text("📝 Reportlar yo'q", reply_markup=back_btn())
        await callback.answer()
        return

    text = "📝 <b>Reportlar:</b>\n\n"
    builder = InlineKeyboardBuilder()
    for report in reports[:10]:
        text += (
            f"#{report['id']} | User: <code>{report['user_id']}</code>\n"
            f"{report['message'][:120]}\n\n"
        )
        builder.button(text=f"✅ #{report['id']} yopish", callback_data=f"close_report_{report['id']}")
    builder.button(text="🔙 Orqaga", callback_data="admin_logs_menu")
    builder.adjust(1)
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("close_report_"))
async def close_report(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    report_id = int(callback.data.replace("close_report_", ""))
    db.process_report(report_id, "closed")
    db.add_admin_action(callback.from_user.id, "report_closed", f"Report #{report_id}")
    await callback.message.edit_text(f"✅ Report #{report_id} yopildi.", reply_markup=back_btn())
    await callback.answer()

# ============ ADMIN MANAGE ============
@router.callback_query(F.data == "admin_manage")
async def manage_admins(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    admins = db.get_all_admins()
    text = f"👨‍💼 <b>Adminlar ({len(admins)}):</b>\n\n"
    for a in admins: text += f"• {a['admin_id']} - {a['role']}\n"
    text += f"\n⭐ Super Admin: <code>{config.SUPER_ADMIN_ID}</code>"
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Admin qo'shish", callback_data="admin_add_admin")
    builder.button(text="➖ Admin o'chirish", callback_data="admin_remove_admin")
    builder.button(text="🔙 Orqaga", callback_data="admin_back")
    builder.adjust(2, 1)
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "admin_add_admin")
async def add_admin(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.edit_text("Admin ID sini yozing:", reply_markup=back_btn())
    await state.set_state(AdminStates.waiting_add_admin_id)
    await callback.answer()

@router.message(AdminStates.waiting_add_admin_id)
async def process_add_admin(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    try:
        uid = int(message.text.strip())
        db.add_admin(uid, "admin", message.from_user.id)
        await message.answer(f"✅ {uid} admin qilindi!")
    except: await message.answer("❌ Noto'g'ri ID!")
    await state.clear()

@router.callback_query(F.data == "admin_remove_admin")
async def remove_admin_cb(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    admins = db.get_all_admins()
    builder = InlineKeyboardBuilder()
    for a in admins:
        builder.button(text=f"❌ {a['admin_id']}", callback_data=f"rem_admin_{a['admin_id']}")
    builder.button(text="🔙 Orqaga", callback_data="admin_manage")
    builder.adjust(1)
    await callback.message.edit_text("O'chiriladigan adminni tanlang:", reply_markup=builder.as_markup())
    await callback.answer()


@router.callback_query(F.data.startswith("rem_admin_"))
async def remove_admin_confirm(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    if not db.is_super_admin(callback.from_user.id):
        await callback.answer("Faqat super admin o'chira oladi!", show_alert=True)
        return

    admin_id = int(callback.data.replace("rem_admin_", ""))
    if admin_id == config.SUPER_ADMIN_ID:
        await callback.answer("Super adminni o'chirib bo'lmaydi!", show_alert=True)
        return

    db.remove_admin(admin_id)
    db.add_admin_action(callback.from_user.id, "admin_removed", f"Admin {admin_id}")
    await callback.message.edit_text(f"✅ {admin_id} adminlikdan olindi!", reply_markup=back_btn())
    await callback.answer("Admin o'chirildi")
