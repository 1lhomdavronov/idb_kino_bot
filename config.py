# config.py
import os

# ============ BOT TOKEN ============
BOT_TOKEN = ""  # @BotFather dan olingan token
BOT_USERNAME = "@IDB_downloader_bot"

# ============ ADMINLAR ============
SUPER_ADMIN_ID =   # Super admin ID (o'z ID'ingiz)
ADMIN_IDS = [SUPER_ADMIN_ID]

# ============ KANALLAR ============
# Admin kanal - barcha yuklashlar shu yerga yuboriladi
ADMIN_CHANNEL_ID = -1003980586580

# Majburiy obuna kanali (foydalanuvchilar obuna bo'lishi shart)
FORCE_SUB_CHANNEL_ID =   # O'z kanal ID'ngiz
FORCE_SUB_CHANNEL_LINK = ""  # O'z kanal link'ingiz
FORCE_SUB_CHANNEL_NAME = ""

FORCE_SUB_CHANNELS = [
    {
        "id": FORCE_SUB_CHANNEL_ID,
        "link": FORCE_SUB_CHANNEL_LINK,
        "name": FORCE_SUB_CHANNEL_NAME
    }
]

# ============ PAPKALAR ============
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOAD_FOLDER = os.path.join(BASE_DIR, "downloads")
DATA_FOLDER = os.path.join(BASE_DIR, "data")
BACKUP_FOLDER = os.path.join(DATA_FOLDER, "backups")
LOGS_FOLDER = os.path.join(DATA_FOLDER, "logs")
DATABASE_PATH = os.path.join(DATA_FOLDER, "database.db")

# ============ LIMITLAR ============
MAX_FILE_SIZE = 150 * 1024 * 1024  # 150 MB oddiy user
PREMIUM_MAX_FILE_SIZE = 1024 * 1024 * 1024  # 1 GB premium
PREMIUM_DAILY_LIMIT = 5  # Premium kunlik katta video limiti

USER_LIMITS = {
    "video": 5,
    "audio": 15,
    "image": 20,
    "window": 600  # 10 daqiqa
}

WAIT_TIME = 5  # Premium bo'lmaganlar uchun kutish vaqti (soniya)

# ============ PREMIUM ============
PREMIUM_PRICES = {
    "1month": {"price": 15000, "days": 30, "name": "1 oy"},
    "3month": {"price": 30000, "days": 90, "name": "3 oy"},
    "12month": {"price": 150000, "days": 365, "name": "12 oy"}
}

# Karta ma'lumotlari (super admin o'zgartira oladi)
CARD_NUMBER = "9860 6067 4618 9475"
CARD_OWNER = "Ilkhomjon Davronov"
CARD_TYPE = "Humo"

# ============ REFERRAL MUKOFOTLARI ============
REFERRAL_REWARDS = {
    5: 7,   # 5 ta referral = 7 kun premium
    10: 30  # 10 ta referral = 30 kun premium
}

# ============ FLOOD HIMOYA ============
FLOOD_CONFIG = {
    "level1": {"time": 5, "count": 2, "action": "warn"},
    "level2": {"time": 10, "count": 5, "action": "block_10min"},
    "level3": {"time": 3600, "count": 30, "action": "block_24h"}
}

# ============ TIL ============
LANGUAGES = ["uz", "ru", "en"]
DEFAULT_LANGUAGE = "uz"

# ============ GURUH ============
GROUP_LINK = "https://t.me/idb_downloader_bot?startgroup=true"

# ============ YOUTUBE FORMATLARI ============
YOUTUBE_FORMATS = {
    "144p": "best[height<=144]",
    "240p": "best[height<=240]",
    "360p": "best[height<=360]",
    "480p": "best[height<=480]",
    "720p": "best[height<=720]",
    "1080p": "best[height<=1080]"
}

# ============ PLATFORMALAR NOMI ============
PLATFORM_NAMES = {
    'instagram': '📷 Instagram',
    'tiktok': '🎵 TikTok',
    'youtube': '▶️ YouTube',
    'facebook': '💬 Facebook',
    'twitter': '✖️ Twitter/X',
    'pinterest': '📌 Pinterest',
    'snapchat': '👻 Snapchat',
    'likee': '❤️ Likee',
    'threads': '🧵 Threads',
    'vk': '💬 VK',
    'reddit': '💬 Reddit',
    'generic': '🌐 Sayt'
}

# ============ REPLY KEYBOARD MATNLARI ============
REPLY_TEXTS = {
    "uz": {
        "profile": "👤 Profil",
        "premium": "⭐ Premium",
        "referral": "🎁 Referral",
        "statistics": "📊 Statistika"
    },
    "ru": {
        "profile": "👤 Профиль",
        "premium": "⭐ Премиум",
        "referral": "🎁 Реферал",
        "statistics": "📊 Статистика"
    },
    "en": {
        "profile": "👤 Profile",
        "premium": "⭐ Premium",
        "referral": "🎁 Referral",
        "statistics": "📊 Statistics"
    }
}