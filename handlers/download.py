# handlers/download.py
import asyncio
import os
import uuid

from aiogram import Bot, F, Router
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineQuery,
    InlineQueryResultArticle,
    InlineQueryResultCachedAudio,
    InlineQueryResultCachedPhoto,
    InlineQueryResultCachedVideo,
    InputTextMessageContent,
    Message,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

import config
from database import db
from services.downloader import detect_platform, downloader
from utils.helpers import escape_html

router = Router()

url_storage: dict[str, str] = {}


def store_url(url: str) -> str:
    short_id = uuid.uuid4().hex[:8]
    url_storage[short_id] = url
    return short_id


def get_url(short_id: str) -> str | None:
    return url_storage.get(short_id)


def remove_url(short_id: str):
    url_storage.pop(short_id, None)


def cache_key(url: str, fmt: str, quality: str | None = None, audio_fmt: str = "mp3") -> str:
    return f"{url}|{fmt}|{quality or ''}|{audio_fmt if fmt == 'audio' else ''}"


def after_download_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Guruhga qo'shish", url=config.GROUP_LINK)
    builder.button(text="🔗 Referal havola", callback_data="referral")
    builder.adjust(2)
    return builder.as_markup()


def media_dl_opts(short_id: str, include_image: bool = False):
    builder = InlineKeyboardBuilder()
    builder.button(text="🎬 Video", callback_data=f"dl_video|{short_id}")
    builder.button(text="🎵 Audio", callback_data=f"dl_audio|{short_id}")
    if include_image:
        builder.button(text="🖼 Rasm", callback_data=f"dl_image|{short_id}")
    builder.button(text="🎧 Qo'shiq", callback_data=f"dl_music|{short_id}")
    builder.button(text="📤 Ulashish", switch_inline_query=url_storage.get(short_id, ""))
    builder.button(text="❌ Bekor qilish", callback_data=f"cancel_dl|{short_id}")
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def yt_opts(short_id: str, formats: list[str] | None = None):
    builder = InlineKeyboardBuilder()
    fmt_list = formats or ["1080p", "720p", "480p", "360p", "240p", "144p"]
    allowed = set(config.YOUTUBE_FORMATS)
    for item in fmt_list:
        if item in allowed:
            builder.button(text=f"📹 {item}", callback_data=f"yt_{item}|{short_id}")
    builder.button(text="🎵 MP3", callback_data=f"yt_audio_mp3|{short_id}")
    builder.button(text="🎵 M4A", callback_data=f"yt_audio_m4a|{short_id}")
    builder.button(text="❌ Bekor qilish", callback_data=f"cancel_dl|{short_id}")
    builder.adjust(3, 3, 2, 1)
    return builder.as_markup()


async def check_sub(bot: Bot, user_id: int) -> bool:
    for channel in config.FORCE_SUB_CHANNELS:
        try:
            member = await bot.get_chat_member(channel["id"], user_id)
            if member.status in ("left", "kicked", "banned"):
                return False
        except Exception:
            return False
    return True


def format_duration(seconds: int | None) -> str:
    seconds = int(seconds or 0)
    if seconds < 60:
        return f"{seconds} soniya"
    if seconds < 3600:
        return f"{seconds // 60} daqiqa"
    hours, minutes = seconds // 3600, (seconds % 3600) // 60
    return f"{hours} soat {minutes} daqiqa" if minutes else f"{hours} soat"


def image_supported(platform: str) -> bool:
    return platform in {"pinterest", "threads", "reddit"}


def limit_message(fmt: str) -> str:
    labels = {"video": "video", "audio": "audio", "image": "rasm"}
    limits = config.USER_LIMITS
    return (
        f"⚠️ {labels.get(fmt, fmt).title()} limiti tugadi.\n"
        f"10 daqiqada: video {limits['video']} ta, audio {limits['audio']} ta, "
        f"rasm {limits['image']} ta.\n"
        "Premiumda limit yo'q."
    )


def build_ad_text(user_id: int, next_download_number: int) -> str:
    ads = db.get_active_ads()
    parts: list[str] = []
    campaign_added = False

    for ad in ads:
        ad_type = ad["type"]
        should_show = False

        if ad_type == "text":
            should_show = True
        elif not campaign_added and ad_type in ("permanent", "timed"):
            should_show = True
            campaign_added = True
        elif not campaign_added and ad_type == "interval":
            interval = max(int(ad["interval_count"] or 1), 1)
            should_show = next_download_number % interval == 0
            campaign_added = should_show
        elif not campaign_added and ad_type == "once" and not db.has_seen_ad(user_id, ad["id"]):
            should_show = True
            campaign_added = True
            db.mark_ad_seen(user_id, ad["id"])

        if should_show:
            parts.append(f"📢 {escape_html(ad['text'])}")
            db.record_ad_show(ad["id"])

        if len("\n\n".join(parts)) > 700:
            break

    return f"\n\n{chr(10).join(parts)}" if parts else ""


def build_caption(user_id: int, platform_name: str) -> str:
    user = db.get_user(user_id)
    next_download_number = (user["total_downloads"] if user else 0) + 1
    ad_text = build_ad_text(user_id, next_download_number)
    return f"✅ <b>Tayyor!</b>\n{platform_name}{ad_text}"


async def send_cached_media(
    message: Message,
    cached: dict,
    caption: str,
):
    dtype = cached["type"]
    file_id = cached["file_id"]
    if dtype == "audio":
        return await message.answer_audio(file_id, caption=caption, parse_mode="HTML", reply_markup=after_download_kb())
    if dtype == "image":
        return await message.answer_photo(file_id, caption=caption, parse_mode="HTML", reply_markup=after_download_kb())
    return await message.answer_video(file_id, caption=caption, parse_mode="HTML", reply_markup=after_download_kb())


async def send_to_admin(bot: Bot, media: str, fmt: str, user, platform_name: str, file_size: int | None = None):
    try:
        size_text = ""
        if file_size:
            size_text = f"\n📏 {file_size / 1048576:.1f} MB"
        caption = (
            "📥 <b>Yangi yuklash</b>\n\n"
            f"👤 {escape_html(user.first_name)} (@{escape_html(user.username or 'N/A')})\n"
            f"📱 {platform_name}{size_text}"
        )
        if fmt == "audio":
            await bot.send_audio(config.ADMIN_CHANNEL_ID, media, caption=caption, parse_mode="HTML")
        elif fmt == "image":
            await bot.send_photo(config.ADMIN_CHANNEL_ID, media, caption=caption, parse_mode="HTML")
        else:
            await bot.send_video(config.ADMIN_CHANNEL_ID, media, caption=caption, parse_mode="HTML")
    except Exception:
        pass


def extract_file_id(message: Message, fmt: str) -> str | None:
    if fmt == "audio" and message.audio:
        return message.audio.file_id
    if fmt == "image" and message.photo:
        return message.photo[-1].file_id
    if fmt == "video" and message.video:
        return message.video.file_id
    return None


@router.message(F.text.startswith("http"))
async def handle_url(message: Message, bot: Bot):
    user = message.from_user
    url = message.text.strip()
    platform = detect_platform(url)

    if db.is_banned(user.id):
        return

    if not await check_sub(bot, user.id):
        from handlers.start import force_sub_keyboard

        await message.answer(
            "⚠️ Botdan foydalanish uchun kanalga obuna bo'ling!",
            reply_markup=force_sub_keyboard(),
            parse_mode="HTML",
        )
        return

    try:
        await message.delete()
    except Exception:
        pass

    platform_name = config.PLATFORM_NAMES.get(platform, "🌐 Sayt")
    short_id = store_url(url)

    if platform == "youtube":
        status = await message.answer("⏳ Ma'lumot olinmoqda...")
        info = await downloader.get_info(url)
        formats = info.get("available_formats", []) if info else None
        text = f"🔗 <b>{platform_name}</b>"
        if info:
            title = escape_html(info["title"][:100])
            text += (
                f"\n📹 {title}"
                f"\n⏱ {format_duration(info.get('duration'))}"
                f"\n👁 {info.get('view_count', 0):,}"
            )
        text += "\n\nFormatni tanlang:"
        await status.edit_text(text, reply_markup=yt_opts(short_id, formats), parse_mode="HTML")
        return

    await message.answer(
        f"🔗 <b>{platform_name}</b>\n\nYuklash turini tanlang:",
        reply_markup=media_dl_opts(short_id, include_image=image_supported(platform)),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("cancel_dl"))
async def cancel_dl(callback: CallbackQuery):
    parts = callback.data.split("|")
    if len(parts) > 1:
        remove_url(parts[1])
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.answer("Bekor qilindi")


@router.callback_query(F.data.startswith("dl_"))
async def dl_media(callback: CallbackQuery, bot: Bot):
    parts = callback.data.split("|")
    if len(parts) < 2:
        await callback.answer("Xatolik!", show_alert=True)
        return

    action, short_id = parts[0], parts[1]
    url = get_url(short_id)
    if not url:
        await callback.answer("Havola eskirgan, qayta yuboring", show_alert=True)
        return

    fmt_map = {
        "dl_video": "video",
        "dl_audio": "audio",
        "dl_music": "audio",
        "dl_image": "image",
    }
    fmt = fmt_map.get(action, "video")

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.answer("Yuklanmoqda...")
    await process_download(callback, bot, url, fmt)


@router.callback_query(F.data.startswith("yt_"))
async def dl_youtube(callback: CallbackQuery, bot: Bot):
    parts = callback.data.split("|")
    if len(parts) < 2:
        await callback.answer("Xatolik!", show_alert=True)
        return

    action, short_id = parts[0], parts[1]
    url = get_url(short_id)
    if not url:
        await callback.answer("Havola eskirgan, qayta yuboring", show_alert=True)
        return

    if action.startswith("yt_audio_"):
        fmt = "audio"
        quality = None
        audio_fmt = action.replace("yt_audio_", "")
    else:
        fmt = "video"
        quality = action.replace("yt_", "")
        audio_fmt = "mp3"

    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.answer("Yuklanmoqda...")
    await process_download(callback, bot, url, fmt, quality, audio_fmt)


async def process_download(
    callback: CallbackQuery,
    bot: Bot,
    url: str,
    fmt: str,
    quality: str | None = None,
    audio_fmt: str = "mp3",
):
    user = callback.from_user
    platform = detect_platform(url)
    platform_name = config.PLATFORM_NAMES.get(platform, "🌐 Sayt")

    if not db.check_limit(user.id, fmt):
        await callback.message.answer(limit_message(fmt))
        return

    key = cache_key(url, fmt, quality, audio_fmt)
    cached = db.get_cached(key)
    caption = build_caption(user.id, platform_name)

    if cached:
        sent = await send_cached_media(callback.message, cached, caption)
        db.add_download(user.id, url, platform, fmt, quality, 0)
        await send_to_admin(bot, cached["file_id"], fmt, user, platform_name)
        return sent

    if not db.is_premium(user.id) and not db.is_admin(user.id):
        wait_time = int(db.get_setting("wait_time", str(config.WAIT_TIME)))
        wait_message = await callback.message.answer(f"⏳ <b>Kutish...</b> {wait_time}s", parse_mode="HTML")
        await asyncio.sleep(wait_time)
        try:
            await wait_message.delete()
        except Exception:
            pass

    status = await callback.message.answer("⏳ <b>Yuklanmoqda...</b>", parse_mode="HTML")

    try:
        file_path = await downloader.download(url, fmt, quality, audio_fmt)
        if not file_path or not os.path.exists(file_path):
            await status.edit_text("❌ Yuklashda xatolik!")
            return

        size = os.path.getsize(file_path)
        regular_limit = int(db.get_setting("max_file_size", str(config.MAX_FILE_SIZE)))
        max_size = config.PREMIUM_MAX_FILE_SIZE if db.is_premium(user.id) else regular_limit
        if size > max_size:
            await status.edit_text("❌ Fayl juda katta!")
            downloader.cleanup(file_path)
            return

        try:
            await status.delete()
        except Exception:
            pass

        media = FSInputFile(file_path)
        if fmt == "audio":
            sent = await callback.message.answer_audio(
                media, caption=caption, parse_mode="HTML", reply_markup=after_download_kb()
            )
        elif fmt == "image":
            sent = await callback.message.answer_photo(
                media, caption=caption, parse_mode="HTML", reply_markup=after_download_kb()
            )
        else:
            sent = await callback.message.answer_video(
                media, caption=caption, parse_mode="HTML", reply_markup=after_download_kb()
            )

        file_id = extract_file_id(sent, fmt)
        if file_id:
            db.add_cache(key, platform, file_id, fmt)

        db.add_download(user.id, url, platform, fmt, quality, size)
        await send_to_admin(bot, FSInputFile(file_path), fmt, user, platform_name, size)
        downloader.cleanup(file_path)
        return sent

    except Exception as error:
        db.add_error_log(platform, str(error), url, user.id)
        try:
            await status.delete()
        except Exception:
            pass
        await callback.message.answer(f"❌ Xatolik!\n<code>{escape_html(str(error)[:200])}</code>", parse_mode="HTML")


@router.inline_query()
async def inline_download(query: InlineQuery):
    url = (query.query or "").strip()
    bot_username = config.BOT_USERNAME.lstrip("@")

    if not url.startswith("http"):
        await query.answer(
            [
                InlineQueryResultArticle(
                    id="help",
                    title="Media havola yuboring",
                    description=f"Masalan: @{bot_username} https://...",
                    input_message_content=InputTextMessageContent(
                        message_text=f"Media yuklash uchun @{bot_username} ga havola yuboring."
                    ),
                )
            ],
            cache_time=1,
            is_personal=True,
        )
        return

    platform = detect_platform(url)
    results = []

    cached_variants = [
        ("video", None, "mp3", "Video"),
        ("audio", None, "mp3", "Audio MP3"),
        ("audio", None, "m4a", "Audio M4A"),
        ("image", None, "mp3", "Rasm"),
    ]
    if platform == "youtube":
        cached_variants.extend((("video", q, "mp3", f"Video {q}") for q in config.YOUTUBE_FORMATS))

    for fmt, quality, audio_fmt, title in cached_variants:
        cached = db.get_cached(cache_key(url, fmt, quality, audio_fmt))
        if not cached:
            continue
        result_id = f"{fmt}_{quality or audio_fmt}"
        if cached["type"] == "audio":
            results.append(
                InlineQueryResultCachedAudio(
                    id=result_id,
                    audio_file_id=cached["file_id"],
                    caption=f"✅ {title}",
                )
            )
        elif cached["type"] == "image":
            results.append(
                InlineQueryResultCachedPhoto(
                    id=result_id,
                    photo_file_id=cached["file_id"],
                    title=title,
                    description="Keshdan yuborish",
                )
            )
        else:
            results.append(
                InlineQueryResultCachedVideo(
                    id=result_id,
                    video_file_id=cached["file_id"],
                    title=title,
                    description="Keshdan yuborish",
                    caption=f"✅ {title}",
                )
            )

    if not results:
        results.append(
            InlineQueryResultArticle(
                id="not_cached",
                title="Avval botda yuklab oling",
                description="Yangi havolalar avval shaxsiy chatda yuklanadi, keyin inline keshdan chiqadi.",
                input_message_content=InputTextMessageContent(
                    message_text=(
                        f"Bu havola hali keshda yo'q:\n{url}\n\n"
                        f"Yuklash uchun @{bot_username} botiga yuboring."
                    )
                ),
            )
        )

    await query.answer(results[:10], cache_time=1, is_personal=True)
