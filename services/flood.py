# services/flood.py
import time
from collections import defaultdict
import config

class FloodProtection:
    """Flood himoyasi"""
    
    def __init__(self):
        self.requests = defaultdict(list)
    
    def check(self, user_id: int) -> tuple:
        """
        Foydalanuvchini flood uchun tekshirish
        
        Returns:
            (level, message) - level 0 = ok, 1 = warn, 2 = block_10min, 3 = block_24h
        """
        now = time.time()
        
        # 1 soatdan eski so'rovlarni tozalash
        self.requests[user_id] = [t for t in self.requests[user_id] if now - t < 3600]
        
        # Yangi so'rovni qo'shish
        self.requests[user_id].append(now)
        recent = self.requests[user_id]
        
        # 3-bosqich: 1 soatda 30 ta so'rov
        if len(recent) >= 30:
            return (3, "1 soatda 30 dan ortiq so'rov. 24 soat blok.")
        
        # 2-bosqich: 10 soniyada 5 ta so'rov
        recent_10s = [t for t in recent if now - t <= 10]
        if len(recent_10s) >= 5:
            return (2, "10 soniyada 5 ta so'rov. 10 daqiqa blok.")
        
        # 1-bosqich: 5 soniyada 2 ta so'rov
        recent_5s = [t for t in recent if now - t <= 5]
        if len(recent_5s) >= 2:
            return (1, "Juda tez so'rov. Ogohlantirish!")
        
        return (0, None)
    
    def reset(self, user_id: int):
        """Foydalanuvchi hisoblagichini tozalash"""
        if user_id in self.requests:
            del self.requests[user_id]
    
    def get_stats(self, user_id: int) -> dict:
        """Foydalanuvchi statistikasini olish"""
        now = time.time()
        recent = [t for t in self.requests[user_id] if now - t < 3600]
        
        return {
            "total_hour": len(recent),
            "last_10s": len([t for t in recent if now - t <= 10]),
            "last_5s": len([t for t in recent if now - t <= 5]),
        }


# Global instance
flood = FloodProtection()