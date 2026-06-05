# database/db.py
import sqlite3
import os
import json
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import config

class Database:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init()
        return cls._instance
    
    def _init(self):
        os.makedirs(config.DATA_FOLDER, exist_ok=True)
        self.conn = sqlite3.connect(config.DATABASE_PATH, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self._create_tables()
        self._insert_defaults()
    
    def _create_tables(self):
        c = self.conn.cursor()
        c.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                first_name TEXT, username TEXT,
                language TEXT DEFAULT 'uz',
                joined_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_downloads INTEGER DEFAULT 0,
                video_downloads INTEGER DEFAULT 0,
                audio_downloads INTEGER DEFAULT 0,
                image_downloads INTEGER DEFAULT 0,
                referral_count INTEGER DEFAULT 0,
                referred_by INTEGER,
                is_premium INTEGER DEFAULT 0,
                premium_until TIMESTAMP,
                is_banned INTEGER DEFAULT 0,
                ban_reason TEXT,
                banned_until TIMESTAMP,
                warnings INTEGER DEFAULT 0,
                seen_ads TEXT DEFAULT '[]'
            );
            CREATE TABLE IF NOT EXISTS admins (
                admin_id INTEGER PRIMARY KEY,
                role TEXT DEFAULT 'admin',
                permissions TEXT DEFAULT '{}',
                added_by INTEGER,
                added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS downloads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, url TEXT, platform TEXT,
                type TEXT, quality TEXT, file_size INTEGER,
                downloaded_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE, platform TEXT,
                file_id TEXT, type TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS premium_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, plan TEXT, amount INTEGER,
                status TEXT DEFAULT 'pending',
                request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processed_by INTEGER, processed_date TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS referrals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                referrer_id INTEGER, referred_id INTEGER,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reward_given INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS advertisements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT, type TEXT,
                interval_count INTEGER DEFAULT 5,
                show_count INTEGER DEFAULT 0,
                max_shows INTEGER,
                start_date TIMESTAMP, end_date TIMESTAMP,
                is_active INTEGER DEFAULT 1,
                created_by INTEGER,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS bans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, banned_by INTEGER,
                reason TEXT,
                ban_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                unban_date TIMESTAMP, is_active INTEGER DEFAULT 1
            );
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, message TEXT,
                status TEXT DEFAULT 'pending',
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS admin_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER, action TEXT, details TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS error_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                error_type TEXT, error_message TEXT,
                url TEXT, user_id INTEGER,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY, value TEXT
            );
            CREATE TABLE IF NOT EXISTS backups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT, size INTEGER,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by INTEGER
            );
            CREATE UNIQUE INDEX IF NOT EXISTS idx_referrals_referred
                ON referrals(referred_id);
            CREATE INDEX IF NOT EXISTS idx_downloads_user_date
                ON downloads(user_id, downloaded_date);
            CREATE INDEX IF NOT EXISTS idx_downloads_user_type_date
                ON downloads(user_id, type, downloaded_date);
        """)
        self.conn.commit()
    
    def _insert_defaults(self):
        c = self.conn.cursor()
        defaults = {
            "wait_time": str(config.WAIT_TIME),
            "max_file_size": str(config.MAX_FILE_SIZE),
            "card_number": config.CARD_NUMBER,
            "card_owner": config.CARD_OWNER,
            "card_type": config.CARD_TYPE,
        }
        for plan, info in config.PREMIUM_PRICES.items():
            defaults[f"premium_price_{plan}"] = str(info["price"])
        for key, value in defaults.items():
            c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (key, value))
        self.conn.commit()
    
    # ============ USER ============
    def get_user(self, user_id: int) -> Optional[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        row = c.fetchone()
        return dict(row) if row else None
    
    def add_user(self, user_id: int, first_name: str, username: str, referred_by: str = None):
        c = self.conn.cursor()
        ref = int(referred_by) if referred_by and referred_by.isdigit() else None
        c.execute("INSERT OR IGNORE INTO users (user_id, first_name, username, referred_by) VALUES (?, ?, ?, ?)",
                  (user_id, first_name, username, ref))
        self.conn.commit()
    
    def update_user(self, user_id: int, **kwargs):
        if not kwargs: return
        c = self.conn.cursor()
        sets = ", ".join([f"{k} = ?" for k in kwargs])
        vals = list(kwargs.values()) + [user_id]
        c.execute(f"UPDATE users SET {sets} WHERE user_id = ?", vals)
        self.conn.commit()
    
    def get_all_users(self) -> List[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM users ORDER BY joined_date DESC")
        return [dict(r) for r in c.fetchall()]
    
    def count_users(self) -> int:
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM users")
        return c.fetchone()[0]
    
    def count_today_users(self) -> int:
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM users WHERE date(joined_date) = date('now')")
        return c.fetchone()[0]
    
    def count_premium_users(self) -> int:
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM users WHERE is_premium = 1")
        return c.fetchone()[0]
    
    def count_banned_users(self) -> int:
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM users WHERE is_banned = 1")
        return c.fetchone()[0]
    
    def is_premium(self, user_id: int) -> bool:
        user = self.get_user(user_id)
        if user and user["is_premium"]:
            if user["premium_until"]:
                if datetime.fromisoformat(user["premium_until"]) < datetime.now():
                    self.update_user(user_id, is_premium=0, premium_until=None)
                    return False
            return True
        return False
    
    def give_premium(self, user_id: int, days: int):
        until = datetime.now() + timedelta(days=days)
        self.update_user(user_id, is_premium=1, premium_until=until.isoformat())
    
    def remove_premium(self, user_id: int):
        self.update_user(user_id, is_premium=0, premium_until=None)
    
    def check_expired_premiums(self) -> int:
        c = self.conn.cursor()
        c.execute("UPDATE users SET is_premium = 0, premium_until = NULL WHERE is_premium = 1 AND premium_until < datetime('now')")
        self.conn.commit()
        return c.rowcount
    
    # ============ ADMIN ============
    def is_admin(self, user_id: int) -> bool:
        if user_id == config.SUPER_ADMIN_ID:
            return True
        c = self.conn.cursor()
        c.execute("SELECT * FROM admins WHERE admin_id = ?", (user_id,))
        return c.fetchone() is not None
    
    def is_super_admin(self, user_id: int) -> bool:
        return user_id == config.SUPER_ADMIN_ID
    
    def add_admin(self, admin_id: int, role: str = "admin", added_by: int = None):
        c = self.conn.cursor()
        c.execute("INSERT OR REPLACE INTO admins (admin_id, role, added_by) VALUES (?, ?, ?)",
                  (admin_id, role, added_by))
        self.conn.commit()
    
    def remove_admin(self, admin_id: int):
        c = self.conn.cursor()
        c.execute("DELETE FROM admins WHERE admin_id = ?", (admin_id,))
        self.conn.commit()
    
    def get_all_admins(self) -> List[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM admins")
        return [dict(r) for r in c.fetchall()]
    
    # ============ BAN ============
    def is_banned(self, user_id: int) -> bool:
        user = self.get_user(user_id)
        if user and user["is_banned"]:
            if user["banned_until"]:
                if datetime.fromisoformat(user["banned_until"]) < datetime.now():
                    self.unban_user(user_id)
                    return False
            return True
        return False
    
    def ban_user(self, user_id: int, banned_by: int, reason: str, hours: float = None):
        c = self.conn.cursor()
        unban = (datetime.now() + timedelta(hours=hours)).isoformat() if hours else None
        c.execute("INSERT INTO bans (user_id, banned_by, reason, unban_date) VALUES (?, ?, ?, ?)",
                  (user_id, banned_by, reason, unban))
        self.update_user(user_id, is_banned=1, ban_reason=reason, banned_until=unban)
        self.conn.commit()
    
    def unban_user(self, user_id: int):
        c = self.conn.cursor()
        c.execute("UPDATE bans SET is_active = 0 WHERE user_id = ? AND is_active = 1", (user_id,))
        self.update_user(user_id, is_banned=0, ban_reason=None, banned_until=None)
        self.conn.commit()
    
    def get_ban_info(self, user_id: int) -> Optional[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM bans WHERE user_id = ? AND is_active = 1 ORDER BY ban_date DESC LIMIT 1", (user_id,))
        row = c.fetchone()
        return dict(row) if row else None
    
    # ============ DOWNLOAD ============
    def add_download(self, user_id: int, url: str, platform: str, dtype: str, quality: str, size: int):
        c = self.conn.cursor()
        c.execute("INSERT INTO downloads (user_id, url, platform, type, quality, file_size) VALUES (?, ?, ?, ?, ?, ?)",
                  (user_id, url, platform, dtype, quality, size))
        user = self.get_user(user_id)
        if user:
            updates = {"total_downloads": user["total_downloads"] + 1}
            if dtype == "video": updates["video_downloads"] = user["video_downloads"] + 1
            elif dtype == "audio": updates["audio_downloads"] = user["audio_downloads"] + 1
            elif dtype == "image": updates["image_downloads"] = user["image_downloads"] + 1
            self.update_user(user_id, **updates)
        self.conn.commit()
    
    def get_user_downloads_window(self, user_id: int, window: int = 600) -> Dict:
        c = self.conn.cursor()
        c.execute("SELECT type, COUNT(*) as cnt FROM downloads WHERE user_id = ? AND datetime(downloaded_date) > datetime('now', ? || ' seconds') GROUP BY type",
                  (user_id, f"-{window}"))
        result = {"video": 0, "audio": 0, "image": 0}
        for row in c.fetchall():
            result[row["type"]] = row["cnt"]
        return result
    
    def check_limits(self, user_id: int) -> bool:
        if self.is_premium(user_id): return True
        counts = self.get_user_downloads_window(user_id, config.USER_LIMITS["window"])
        if counts["video"] >= config.USER_LIMITS["video"]: return False
        if counts["audio"] >= config.USER_LIMITS["audio"]: return False
        if counts["image"] >= config.USER_LIMITS["image"]: return False
        return True

    def check_limit(self, user_id: int, dtype: str) -> bool:
        if self.is_premium(user_id):
            return True
        if dtype not in ("video", "audio", "image"):
            return False
        counts = self.get_user_downloads_window(user_id, config.USER_LIMITS["window"])
        return counts[dtype] < config.USER_LIMITS[dtype]
    
    def get_download_stats(self) -> Dict:
        c = self.conn.cursor()
        c.execute("SELECT type, COUNT(*) as cnt FROM downloads GROUP BY type")
        result = {"video": 0, "audio": 0, "image": 0, "total": 0}
        for row in c.fetchall():
            result[row["type"]] = row["cnt"]
            result["total"] += row["cnt"]
        return result
    
    # ============ CACHE ============
    def get_cached(self, url: str) -> Optional[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM cache WHERE url = ?", (url,))
        row = c.fetchone()
        return dict(row) if row else None
    
    def add_cache(self, url: str, platform: str, file_id: str, dtype: str):
        c = self.conn.cursor()
        c.execute("INSERT OR REPLACE INTO cache (url, platform, file_id, type) VALUES (?, ?, ?, ?)",
                  (url, platform, file_id, dtype))
        self.conn.commit()
    
    # ============ PREMIUM REQUEST ============
    def add_premium_request(self, user_id: int, plan: str, amount: int):
        c = self.conn.cursor()
        c.execute("INSERT INTO premium_requests (user_id, plan, amount) VALUES (?, ?, ?)", (user_id, plan, amount))
        self.conn.commit()
    
    def get_pending_premium_requests(self) -> List[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM premium_requests WHERE status = 'pending' ORDER BY request_date")
        return [dict(r) for r in c.fetchall()]
    
    def get_premium_request(self, req_id: int) -> Optional[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM premium_requests WHERE id = ?", (req_id,))
        row = c.fetchone()
        return dict(row) if row else None
    
    def process_premium_request(self, req_id: int, status: str, admin_id: int):
        c = self.conn.cursor()
        c.execute("UPDATE premium_requests SET status = ?, processed_by = ?, processed_date = CURRENT_TIMESTAMP WHERE id = ?",
                  (status, admin_id, req_id))
        self.conn.commit()
    
    # ============ REFERRAL ============
    def add_referral(self, referrer_id: int, referred_id: int) -> Optional[int]:
        c = self.conn.cursor()
        c.execute("INSERT OR IGNORE INTO referrals (referrer_id, referred_id) VALUES (?, ?)", (referrer_id, referred_id))
        c.execute("UPDATE users SET referral_count = (SELECT COUNT(*) FROM referrals WHERE referrer_id = ?) WHERE user_id = ?",
                  (referrer_id, referrer_id))
        self.conn.commit()
        
        user = self.get_user(referrer_id)
        if user:
            for refs, days in config.REFERRAL_REWARDS.items():
                if user["referral_count"] == refs:
                    self.give_premium(referrer_id, days)
                    return days
        return None
    
    # ============ ADVERTISEMENT ============
    def add_ad(self, text: str, ad_type: str, interval: int = 5, max_shows: int = None,
               start_date: str = None, end_date: str = None, created_by: int = None):
        c = self.conn.cursor()
        c.execute("INSERT INTO advertisements (text, type, interval_count, max_shows, start_date, end_date, created_by) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (text, ad_type, interval, max_shows, start_date, end_date, created_by))
        self.conn.commit()
    
    def get_active_ads(self) -> List[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM advertisements WHERE is_active = 1 AND (end_date IS NULL OR datetime(end_date) > datetime('now'))")
        return [dict(r) for r in c.fetchall()]
    
    def get_all_ads(self) -> List[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM advertisements ORDER BY created_date DESC")
        return [dict(r) for r in c.fetchall()]
    
    def update_ad_show_count(self, ad_id: int):
        c = self.conn.cursor()
        c.execute("UPDATE advertisements SET show_count = show_count + 1 WHERE id = ?", (ad_id,))
        self.conn.commit()

    def record_ad_show(self, ad_id: int):
        c = self.conn.cursor()
        c.execute("UPDATE advertisements SET show_count = show_count + 1 WHERE id = ?", (ad_id,))
        c.execute("SELECT show_count, max_shows FROM advertisements WHERE id = ?", (ad_id,))
        row = c.fetchone()
        if row and row["max_shows"] is not None and row["show_count"] >= row["max_shows"]:
            c.execute("UPDATE advertisements SET is_active = 0 WHERE id = ?", (ad_id,))
        self.conn.commit()
    
    def deactivate_ad(self, ad_id: int):
        c = self.conn.cursor()
        c.execute("UPDATE advertisements SET is_active = 0 WHERE id = ?", (ad_id,))
        self.conn.commit()
    
    def has_seen_ad(self, user_id: int, ad_id: int) -> bool:
        user = self.get_user(user_id)
        if user:
            seen = json.loads(user["seen_ads"] or "[]")
            return ad_id in seen
        return False
    
    def mark_ad_seen(self, user_id: int, ad_id: int):
        user = self.get_user(user_id)
        if user:
            seen = json.loads(user["seen_ads"] or "[]")
            if ad_id not in seen:
                seen.append(ad_id)
                self.update_user(user_id, seen_ads=json.dumps(seen))
    
    # ============ REPORT ============
    def add_report(self, user_id: int, message: str):
        c = self.conn.cursor()
        c.execute("INSERT INTO reports (user_id, message) VALUES (?, ?)", (user_id, message))
        self.conn.commit()
    
    def get_pending_reports(self) -> List[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM reports WHERE status = 'pending' ORDER BY date DESC")
        return [dict(r) for r in c.fetchall()]
    
    def process_report(self, report_id: int, status: str):
        c = self.conn.cursor()
        c.execute("UPDATE reports SET status = ? WHERE id = ?", (status, report_id))
        self.conn.commit()
    
    # ============ ERROR LOG ============
    def add_error_log(self, error_type: str, error_message: str, url: str = "", user_id: int = None):
        c = self.conn.cursor()
        c.execute("INSERT INTO error_logs (error_type, error_message, url, user_id) VALUES (?, ?, ?, ?)",
                  (error_type, str(error_message)[:500], url, user_id))
        self.conn.commit()
    
    def get_error_logs(self, limit: int = 50) -> List[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM error_logs ORDER BY date DESC LIMIT ?", (limit,))
        return [dict(r) for r in c.fetchall()]
    
    # ============ ADMIN ACTIONS ============
    def add_admin_action(self, admin_id: int, action: str, details: str = ""):
        c = self.conn.cursor()
        c.execute("INSERT INTO admin_actions (admin_id, action, details) VALUES (?, ?, ?)", (admin_id, action, details))
        self.conn.commit()
    
    def get_admin_actions(self, limit: int = 50) -> List[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM admin_actions ORDER BY date DESC LIMIT ?", (limit,))
        return [dict(r) for r in c.fetchall()]
    
    # ============ SETTINGS ============
    def get_setting(self, key: str, default: str = None) -> str:
        c = self.conn.cursor()
        c.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = c.fetchone()
        return row["value"] if row else default
    
    def set_setting(self, key: str, value: str):
        c = self.conn.cursor()
        c.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
        self.conn.commit()

    def get_premium_price(self, plan: str) -> int:
        default = config.PREMIUM_PRICES.get(plan, {}).get("price", 0)
        value = self.get_setting(f"premium_price_{plan}", str(default))
        try:
            return int(value)
        except (TypeError, ValueError):
            return int(default)

    def set_premium_price(self, plan: str, price: int):
        if plan not in config.PREMIUM_PRICES:
            raise ValueError("Unknown premium plan")
        self.set_setting(f"premium_price_{plan}", str(price))
    
    # ============ BACKUP ============
    def add_backup(self, filename: str, size: int, created_by: int = None):
        c = self.conn.cursor()
        c.execute("INSERT INTO backups (filename, size, created_by) VALUES (?, ?, ?)", (filename, size, created_by))
        self.conn.commit()
    
    def get_backups(self) -> List[Dict]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM backups ORDER BY created_date DESC")
        return [dict(r) for r in c.fetchall()]
    
    # ============ DASHBOARD ============
    def get_dashboard_stats(self) -> Dict:
        downloads = self.get_download_stats()
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM referrals")
        ref_count = c.fetchone()[0]
        
        return {
            "total_users": self.count_users(),
            "today_users": self.count_today_users(),
            "premium_users": self.count_premium_users(),
            "banned_users": self.count_banned_users(),
            "video_count": downloads["video"],
            "audio_count": downloads["audio"],
            "image_count": downloads["image"],
            "total_downloads": downloads["total"],
            "referral_count": ref_count
        }
    
    def close(self):
        if self.conn:
            self.conn.close()


db = Database()
