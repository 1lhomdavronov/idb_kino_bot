# middleware/ban.py
from typing import Any, Callable, Dict, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery

import config


class BanMiddleware(BaseMiddleware):
    """Ban tekshirish middleware"""
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        user = event.from_user
        
        if not user:
            return await handler(event, data)
        
        # /start va /report komandalarini o'tkazish
        if hasattr(event, 'text') and event.text:
            if event.text.startswith('/start') or event.text.startswith('/report'):
                return await handler(event, data)
        
        # Adminlarni tekshirmaslik
        from database import db
        if db.is_admin(user.id):
            return await handler(event, data)
        
        # Ban tekshirish
        if db.is_banned(user.id):
            ban_info = db.get_ban_info(user.id)
            reason = ban_info['reason'] if ban_info else "Noma'lum"
            
            # Callback query bo'lsa
            if isinstance(event, CallbackQuery):
                await event.answer(
                    f"🚫 Siz bloklangansiz!\nSabab: {reason}",
                    show_alert=True
                )
                return
            
            # Oddiy xabar bo'lsa
            await event.answer(
                f"🚫 <b>Siz bloklangansiz!</b>\n\n"
                f"Sabab: {reason}\n\n"
                f"Report yuborish uchun: /report",
                parse_mode="HTML"
            )
            return
        
        return await handler(event, data)