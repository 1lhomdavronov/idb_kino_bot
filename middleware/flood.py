# middleware/flood.py
import time
from typing import Any, Callable, Dict, Awaitable
from collections import defaultdict
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery

import config


class FloodMiddleware(BaseMiddleware):
    """Flood himoya middleware"""
    
    def __init__(self):
        self.requests = defaultdict(list)
        self.warnings = defaultdict(int)
        super().__init__()
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        user = event.from_user
        
        if not user:
            return await handler(event, data)
        
        # Callback query bo'lsa tekshirmaslik
        if isinstance(event, CallbackQuery):
            return await handler(event, data)
        
        # Faqat havola yuborilganda tekshirish
        if not hasattr(event, 'text') or not event.text or not event.text.startswith('http'):
            return await handler(event, data)
        
        # Adminlarni tekshirmaslik
        from database import db
        if db.is_admin(user.id):
            return await handler(event, data)
        
        # Premiumlarni tekshirmaslik
        if db.is_premium(user.id):
            return await handler(event, data)
        
        # Flood tekshirish
        now = time.time()
        user_id = user.id
        
        self.requests[user_id] = [t for t in self.requests[user_id] if now - t < 3600]
        self.requests[user_id].append(now)
        recent = self.requests[user_id]
        
        # 3-bosqich: 1 soatda 30 ta
        if len(recent) >= 30:
            db.ban_user(user_id, 0, "Flood: 1 soatda 30+ so'rov", 24)
            await event.answer("🚫 <b>Flood!</b>\n24 soat bloklandingiz.", parse_mode="HTML")
            return
        
        # 2-bosqich: 10 soniyada 5 ta
        recent_10s = [t for t in recent if now - t <= 10]
        if len(recent_10s) >= 5:
            db.ban_user(user_id, 0, "Flood: 10 soniyada 5 ta so'rov", 0.17)
            await event.answer("🚫 <b>Flood!</b>\n10 daqiqa bloklandingiz.", parse_mode="HTML")
            return
        
        # 1-bosqich: 5 soniyada 2 ta
        recent_5s = [t for t in recent if now - t <= 5]
        if len(recent_5s) >= 2:
            self.warnings[user_id] += 1
            await event.answer(
                f"⚠️ <b>Juda tez so'rov!</b>\nOgohlantirish: {self.warnings[user_id]}/3",
                parse_mode="HTML"
            )
            if self.warnings[user_id] >= 3:
                db.ban_user(user_id, 0, "3 ta ogohlantirish", 1)
                self.warnings[user_id] = 0
                await event.answer("🚫 3 ta ogohlantirish! 1 soat blok.", parse_mode="HTML")
            return
        
        return await handler(event, data)