# keyboards/inline.py
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
import config


def main_menu():
    """Asosiy menyu"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="➕ Guruhga qo'shish", url=config.GROUP_LINK))
    builder.add(InlineKeyboardButton(text="🔗 Referal havola", callback_data="referral"))
    builder.add(InlineKeyboardButton(text="⭐ Premium", callback_data="premium_info"))
    builder.add(InlineKeyboardButton(text="ℹ️ Yordam", callback_data="help"))
    builder.adjust(2, 2)
    return builder.as_markup()


def after_download():
    """Yuklashdan keyingi tugmalar"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="➕ Guruhga qo'shish", url=config.GROUP_LINK))
    builder.add(InlineKeyboardButton(text="🔗 Referal havola", callback_data="referral"))
    builder.adjust(2)
    return builder.as_markup()


def force_sub_keyboard():
    """Majburiy obuna tugmalari"""
    builder = InlineKeyboardBuilder()
    for ch in config.FORCE_SUB_CHANNELS:
        builder.add(InlineKeyboardButton(text=ch['name'], url=ch['link']))
    builder.add(InlineKeyboardButton(text="✅ Obuna bo'ldim", callback_data="check_sub"))
    builder.adjust(1)
    return builder.as_markup()


def video_dl_opts(url: str):
    """Video yuklash opsiyalari (Instagram, TikTok, Facebook...)"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🎬 Video", callback_data=f"dl_video|{url}"))
    builder.add(InlineKeyboardButton(text="🎵 Audio", callback_data=f"dl_audio|{url}"))
    builder.add(InlineKeyboardButton(text="🎵 Qo'shiq yuklash", callback_data=f"dl_music|{url}"))
    builder.add(InlineKeyboardButton(text="📤 Ulashish", switch_inline_query=url))
    builder.add(InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_dl"))
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def yt_opts(url: str, formats: list = None):
    """YouTube format tanlash"""
    builder = InlineKeyboardBuilder()
    
    fmt_list = formats or ["1080p", "720p", "480p", "360p", "240p", "144p"]
    for f in fmt_list:
        builder.add(InlineKeyboardButton(text=f"📹 {f}", callback_data=f"yt_{f}|{url}"))
    
    builder.add(InlineKeyboardButton(text="🎵 MP3", callback_data=f"yt_audio_mp3|{url}"))
    builder.add(InlineKeyboardButton(text="🎵 M4A", callback_data=f"yt_audio_m4a|{url}"))
    builder.add(InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_dl"))
    builder.adjust(3, 3, 2, 1)
    return builder.as_markup()


def audio_fmt_opts(url: str):
    """Audio format tanlash (MP3, M4A, WAV)"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🎵 MP3", callback_data=f"audio_mp3|{url}"))
    builder.add(InlineKeyboardButton(text="🎵 M4A", callback_data=f"audio_m4a|{url}"))
    builder.add(InlineKeyboardButton(text="🎵 WAV", callback_data=f"audio_wav|{url}"))
    builder.add(InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_dl"))
    builder.adjust(3, 1)
    return builder.as_markup()


# ==================== ADMIN ====================

def admin_panel():
    """Admin asosiy paneli"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📊 Dashboard", callback_data="admin_dashboard"))
    builder.add(InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin_users_list"))
    builder.add(InlineKeyboardButton(text="⭐ Premium panel", callback_data="admin_premium_panel"))
    builder.add(InlineKeyboardButton(text="📢 Reklama panel", callback_data="admin_ad_panel"))
    builder.add(InlineKeyboardButton(text="📋 Loglar", callback_data="admin_logs_menu"))
    builder.add(InlineKeyboardButton(text="💾 Backup", callback_data="admin_backup_menu"))
    builder.add(InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="admin_settings"))
    builder.add(InlineKeyboardButton(text="👨‍💼 Adminlar", callback_data="admin_manage"))
    builder.add(InlineKeyboardButton(text="🔙 Yopish", callback_data="close_admin"))
    builder.adjust(2, 2, 2, 2, 1)
    return builder.as_markup()


def back_btn(callback_data: str = "admin_back"):
    """Orqaga tugmasi"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data=callback_data))
    return builder.as_markup()


def premium_panel():
    """Premium admin paneli"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📋 So'rovlar", callback_data="admin_premium_requests"))
    builder.add(InlineKeyboardButton(text="⭐ Premium berish", callback_data="admin_give_premium_manual"))
    builder.add(InlineKeyboardButton(text="❌ Premium olish", callback_data="admin_remove_premium_manual"))
    builder.add(InlineKeyboardButton(text="💳 Karta o'zgartirish", callback_data="admin_edit_card"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back"))
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def ad_panel():
    """Reklama admin paneli"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="➕ Yangi reklama", callback_data="admin_new_ad"))
    builder.add(InlineKeyboardButton(text="📊 Statistikasi", callback_data="admin_ad_stats"))
    builder.add(InlineKeyboardButton(text="❌ O'chirish", callback_data="admin_delete_ad"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back"))
    builder.adjust(2, 2)
    return builder.as_markup()


def ad_type_selection():
    """Reklama turini tanlash"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="⏰ Vaqtli", callback_data="ad_type_timed"))
    builder.add(InlineKeyboardButton(text="🔄 Intervalli", callback_data="ad_type_interval"))
    builder.add(InlineKeyboardButton(text="📌 Doimiy", callback_data="ad_type_permanent"))
    builder.add(InlineKeyboardButton(text="📝 Matnli", callback_data="ad_type_text"))
    builder.add(InlineKeyboardButton(text="1️⃣ Bir martalik", callback_data="ad_type_once"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_ad_panel"))
    builder.adjust(2, 2, 2)
    return builder.as_markup()


def ad_duration():
    """Vaqtli reklama muddati"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="24 soat", callback_data="ad_dur_24h"))
    builder.add(InlineKeyboardButton(text="3 kun", callback_data="ad_dur_3d"))
    builder.add(InlineKeyboardButton(text="7 kun", callback_data="ad_dur_7d"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_ad_panel"))
    builder.adjust(3, 1)
    return builder.as_markup()


def ad_interval():
    """Intervalli reklama oralig'i"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="Har 5 ta", callback_data="ad_int_5"))
    builder.add(InlineKeyboardButton(text="Har 10 ta", callback_data="ad_int_10"))
    builder.add(InlineKeyboardButton(text="Har 20 ta", callback_data="ad_int_20"))
    builder.adjust(3)
    return builder.as_markup()


def backup_menu():
    """Backup menyusi"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="💾 Backup olish", callback_data="create_backup"))
    builder.add(InlineKeyboardButton(text="📋 Ro'yxat", callback_data="backup_list"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back"))
    builder.adjust(2, 1)
    return builder.as_markup()


def logs_menu():
    """Loglar menyusi"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📋 Admin Action Log", callback_data="admin_action_logs"))
    builder.add(InlineKeyboardButton(text="❌ Error Log", callback_data="admin_error_logs"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back"))
    builder.adjust(1)
    return builder.as_markup()


def settings_menu():
    """Sozlamalar"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="⏳ Kutish vaqti", callback_data="edit_wait"))
    builder.add(InlineKeyboardButton(text="📏 Fayl limiti", callback_data="edit_file_limit"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back"))
    builder.adjust(1)
    return builder.as_markup()


def manage_admins():
    """Adminlarni boshqarish"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="➕ Admin qo'shish", callback_data="admin_add_admin"))
    builder.add(InlineKeyboardButton(text="➖ Admin o'chirish", callback_data="admin_remove_admin"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back"))
    builder.adjust(2, 1)
    return builder.as_markup()


def edit_card():
    """Karta ma'lumotlarini o'zgartirish"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="✏️ Karta raqami", callback_data="edit_card_number"))
    builder.add(InlineKeyboardButton(text="✏️ Oluvchi", callback_data="edit_card_owner"))
    builder.add(InlineKeyboardButton(text="✏️ Karta turi", callback_data="edit_card_type"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_premium_panel"))
    builder.adjust(1)
    return builder.as_markup()


def card_type_selection():
    """Karta turini tanlash"""
    builder = InlineKeyboardBuilder()
    for t in ["Humo", "UzCard", "Visa", "MasterCard"]:
        builder.add(InlineKeyboardButton(text=t, callback_data=f"set_card_type_{t}"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_edit_card"))
    builder.adjust(2)
    return builder.as_markup()


# ==================== PREMIUM ====================

def premium_info_kb():
    """Premium ma'lumot"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="💳 Premium olish", callback_data="buy_premium"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_main"))
    return builder.as_markup()


def premium_plan_kb():
    """Premium tarif tanlash"""
    builder = InlineKeyboardBuilder()
    for plan, info in config.PREMIUM_PRICES.items():
        builder.add(InlineKeyboardButton(
            text=f"⭐ {info['name']} - {info['price']:,} so'm",
            callback_data=f"select_premium_{plan}"
        ))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_main"))
    builder.adjust(1)
    return builder.as_markup()


def premium_approve_kb(req_id: int):
    """Premium so'rovini tasdiqlash/rad etish"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"approve_prem_{req_id}"))
    builder.add(InlineKeyboardButton(text="❌ Rad etish", callback_data=f"reject_prem_{req_id}"))
    builder.adjust(2)
    return builder.as_markup()


# ==================== BOSHQA ====================

def user_actions(user_id: int, is_banned: bool = False):
    """Foydalanuvchi uchun admin amallari"""
    builder = InlineKeyboardBuilder()
    if is_banned:
        builder.add(InlineKeyboardButton(text="✅ Unban", callback_data=f"unban_{user_id}"))
    else:
        builder.add(InlineKeyboardButton(text="🚫 Ban", callback_data=f"ban_{user_id}"))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_users_list"))
    builder.adjust(1)
    return builder.as_markup()


def language_selection():
    """Til tanlash"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang_uz"))
    builder.add(InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"))
    builder.add(InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"))
    builder.adjust(3)
    return builder.as_markup()


def cancel_button():
    """Bekor qilish tugmasi"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_dl"))
    return builder.as_markup()


def refresh_button(callback_data: str = "admin_dashboard"):
    """Yangilash tugmasi"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🔄 Yangilash", callback_data=callback_data))
    builder.add(InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back"))
    builder.adjust(1)
    return builder.as_markup()