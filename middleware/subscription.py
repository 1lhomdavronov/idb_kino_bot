# middleware/subscription.py
from typing import Any, Callable, Dict, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

import config


class SubscriptionMiddleware(BaseMiddleware):
    """Majburiy obuna tekshirish middleware"""
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        user = event.from_user
        
        if not user:
            return await handler(event, data)
        
        # /start komandasini tekshirmaslik
        if hasattr(event, 'text') and event.text and event.text.startswith('/start'):
            return await handler(event, data)
        
        # Callback query bo'lsa tekshirmaslik
        if isinstance(event, CallbackQuery):
            return await handler(event, data)
        
        # Adminlarni tekshirmaslik
        from database import db
        if db.is_admin(user.id):
            return await handler(event, data)
        
        # Obuna tekshirish
        bot = data.get('bot')
        if bot:
            is_subscribed = await self._check_subscription(bot, user.id)
            
            if not is_subscribed:
                # Havola bo'lsa
                if event.text and event.text.startswith('http'):
                    builder = InlineKeyboardBuilder()
                    for ch in config.FORCE_SUB_CHANNELS:
                        builder.button(text=ch['name'], url=ch['link'])
                    builder.button(text="✅ Tekshirish", callback_data="check_sub")
                    builder.adjust(1)
                    
                    await event.answer(
                        "⚠️ <b>Botdan foydalanish uchun kanalga obuna bo'ling!</b>\n\n"
                        "Obuna bo'lib, tekshirish tugmasini bosing.",
                        reply_markup=builder.as_markup(),
                        parse_mode="HTML"
                    )
                    return
        
        return await handler(event, data)
    
    async def _check_subscription(self, bot, user_id: int) -> bool:
        for channel in config.FORCE_SUB_CHANNELS:
            try:
                member = await bot.get_chat_member(channel['id'], user_id)
                if member.status in ['left', 'kicked', 'banned']:
                    return False
            except Exception:
                return False
        return True