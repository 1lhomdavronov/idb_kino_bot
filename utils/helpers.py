# utils/helpers.py
import re
import os
from typing import Optional
from datetime import datetime, timedelta


def format_duration(seconds: int) -> str:
    """Vaqtni o'qiladigan ko'rinishga o'tkazish"""
    if seconds < 60:
        return f"{seconds} soniya"
    elif seconds < 3600:
        return f"{seconds // 60} daqiqa"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        if minutes > 0:
            return f"{hours} soat {minutes} daqiqa"
        return f"{hours} soat"


def format_file_size(size_bytes: int) -> str:
    """Fayl hajmini o'qiladigan ko'rinishga o'tkazish"""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


def format_number(num: int) -> str:
    """Raqamni qisqartirilgan ko'rinishga o'tkazish"""
    if num < 1000:
        return str(num)
    elif num < 1000000:
        return f"{num / 1000:.1f}K"
    elif num < 1000000000:
        return f"{num / 1000000:.1f}M"
    else:
        return f"{num / 1000000000:.1f}B"


def detect_platform(url: str) -> str:
    """Havola qaysi platformaga tegishli ekanligini aniqlash"""
    platforms = {
        'instagram.com': 'instagram',
        'tiktok.com': 'tiktok',
        'vm.tiktok.com': 'tiktok',
        'youtube.com': 'youtube',
        'youtu.be': 'youtube',
        'twitter.com': 'twitter',
        'x.com': 'twitter',
        'facebook.com': 'facebook',
        'fb.com': 'facebook',
        'fb.watch': 'facebook',
        'pinterest.com': 'pinterest',
        'pin.it': 'pinterest',
        'likee.video': 'likee',
        'snapchat.com': 'snapchat',
        'vk.com': 'vk',
        'reddit.com': 'reddit',
        'threads.net': 'threads',
    }
    
    url_lower = url.lower()
    
    for domain, platform in platforms.items():
        if domain in url_lower:
            return platform
    
    return 'generic'


def clean_filename(filename: str) -> str:
    """Fayl nomini tozalash (maxsus belgilarni olib tashlash)"""
    # Fayl kengaytmasini ajratish
    name, ext = os.path.splitext(filename)
    
    # Maxsus belgilarni olib tashlash
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    name = re.sub(r'\s+', '_', name)
    name = name.strip('.')
    
    # Juda uzun nomlarni qisqartirish
    if len(name) > 100:
        name = name[:100]
    
    return f"{name}{ext}"


def get_file_extension(file_path: str) -> str:
    """Fayl kengaytmasini olish"""
    return os.path.splitext(file_path)[1].lower()


def is_valid_url(url: str) -> bool:
    """URL haqiqiyligini tekshirish"""
    url_pattern = re.compile(
        r'^(https?://)?'
        r'([\w-]+\.)+[\w-]+'
        r'(/[\w\-./?%&=]*)?$'
    )
    return bool(url_pattern.match(url))


def time_ago(date_str: str) -> str:
    """Sanadan qancha vaqt o'tganini hisoblash"""
    if not date_str:
        return "Nomalum"
    
    try:
        date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        now = datetime.now()
        diff = now - date.replace(tzinfo=None)
        
        if diff.days > 365:
            years = diff.days // 365
            return f"{years} yil oldin"
        elif diff.days > 30:
            months = diff.days // 30
            return f"{months} oy oldin"
        elif diff.days > 0:
            return f"{diff.days} kun oldin"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} soat oldin"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} daqiqa oldin"
        else:
            return "Hozirgina"
    except:
        return "Nomalum"


def truncate_text(text: str, max_length: int = 100) -> str:
    """Matnni qisqartirish"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def escape_html(text: str) -> str:
    """HTML belgilarini ekranlash"""
    html_chars = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;',
    }
    for char, entity in html_chars.items():
        text = text.replace(char, entity)
    return text


def generate_referral_link(user_id: int, bot_username: str) -> str:
    """Referal havola yaratish"""
    return f"https://t.me/{bot_username.lstrip('@')}?start={user_id}"


def get_platform_emoji(platform: str) -> str:
    """Platforma uchun emoji qaytarish"""
    emojis = {
        'instagram': '📷',
        'tiktok': '🎵',
        'youtube': '▶️',
        'facebook': '💬',
        'twitter': '✖️',
        'pinterest': '📌',
        'snapchat': '👻',
        'likee': '❤️',
        'threads': '🧵',
        'vk': '💬',
        'reddit': '💬',
        'generic': '🌐',
    }
    return emojis.get(platform, '🌐')


def get_platform_name(platform: str) -> str:
    """Platforma nomini qaytarish"""
    names = {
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
        'generic': '🌐 Sayt',
    }
    return names.get(platform, '🌐 Sayt')


def split_list(lst: list, chunk_size: int = 10) -> list:
    """Ro'yxatni qismlarga bo'lish"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def get_premium_until(premium_until_str: str) -> str:
    """Premium tugash vaqtini formatlash"""
    if not premium_until_str:
        return "Nomalum"
    
    try:
        until = datetime.fromisoformat(premium_until_str)
        now = datetime.now()
        days_left = (until - now).days
        
        if days_left < 0:
            return "Tugagan"
        elif days_left == 0:
            return "Bugun tugaydi"
        elif days_left == 1:
            return "1 kun qoldi"
        else:
            return f"{days_left} kun qoldi"
    except:
        return "Nomalum"