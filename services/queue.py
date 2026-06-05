# services/queue.py
import asyncio
import logging
from collections import defaultdict
from typing import Optional

logger = logging.getLogger(__name__)


class DownloadQueue:
    """Yuklash navbati"""
    
    def __init__(self):
        self.queue = asyncio.Queue()
        self.user_positions = {}
        self.processing = False
    
    async def add(self, user_id: int, url: str, platform: str, fmt: str) -> int:
        """Navbatga qo'shish"""
        position = self.queue.qsize() + 1
        item = {
            "user_id": user_id,
            "url": url,
            "platform": platform,
            "format": fmt,
            "position": position
        }
        await self.queue.put(item)
        self.user_positions[user_id] = position
        logger.info(f"Navbatga qo'shildi: User {user_id}, Position {position}")
        return position
    
    async def get_position(self, user_id: int) -> int:
        """Foydalanuvchining navbatdagi pozitsiyasi"""
        return self.user_positions.get(user_id, 0)
    
    async def remove(self, user_id: int):
        """Navbatdan o'chirish"""
        if user_id in self.user_positions:
            del self.user_positions[user_id]
    
    async def get_next(self) -> Optional[dict]:
        """Keyingi elementni olish"""
        if self.queue.empty():
            return None
        item = await self.queue.get()
        if item["user_id"] in self.user_positions:
            del self.user_positions[item["user_id"]]
        return item
    
    @property
    def size(self) -> int:
        """Navbat hajmi"""
        return self.queue.qsize()
    
    def clear(self):
        """Navbatni tozalash"""
        while not self.queue.empty():
            self.queue.get_nowait()
        self.user_positions.clear()


# Global instance
queue = DownloadQueue()