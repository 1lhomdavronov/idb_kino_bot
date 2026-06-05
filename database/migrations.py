# database/migrations.py
import sqlite3
import os
import config

def run_migrations():
    """Barcha migratsiyalarni bajarish"""
    os.makedirs(config.DATA_FOLDER, exist_ok=True)
    conn = sqlite3.connect(config.DATABASE_PATH)
    cursor = conn.cursor()
    
    # Versiya jadvalini yaratish
    cursor.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER)")
    
    # Joriy versiyani olish
    cursor.execute("SELECT MAX(version) FROM schema_version")
    row = cursor.fetchone()
    current = row[0] if row and row[0] else 0
    
    migrations = [
        # v1
        """CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY, first_name TEXT, username TEXT,
            language TEXT DEFAULT 'uz', joined_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_downloads INTEGER DEFAULT 0, video_downloads INTEGER DEFAULT 0,
            audio_downloads INTEGER DEFAULT 0, image_downloads INTEGER DEFAULT 0,
            referral_count INTEGER DEFAULT 0, referred_by INTEGER,
            is_premium INTEGER DEFAULT 0, premium_until TIMESTAMP,
            is_banned INTEGER DEFAULT 0, ban_reason TEXT, banned_until TIMESTAMP,
            warnings INTEGER DEFAULT 0, seen_ads TEXT DEFAULT '[]'
        )""",
        """CREATE TABLE IF NOT EXISTS admins (
            admin_id INTEGER PRIMARY KEY, role TEXT DEFAULT 'admin',
            permissions TEXT DEFAULT '{}', added_by INTEGER,
            added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS downloads (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
            url TEXT, platform TEXT, type TEXT, quality TEXT,
            file_size INTEGER, downloaded_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT, url TEXT UNIQUE,
            platform TEXT, file_id TEXT, type TEXT,
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS premium_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
            plan TEXT, amount INTEGER, status TEXT DEFAULT 'pending',
            request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            processed_by INTEGER, processed_date TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS referrals (
            id INTEGER PRIMARY KEY AUTOINCREMENT, referrer_id INTEGER,
            referred_id INTEGER, date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            reward_given INTEGER DEFAULT 0
        )""",
        """CREATE TABLE IF NOT EXISTS advertisements (
            id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, type TEXT,
            interval_count INTEGER DEFAULT 5, show_count INTEGER DEFAULT 0,
            max_shows INTEGER, start_date TIMESTAMP, end_date TIMESTAMP,
            is_active INTEGER DEFAULT 1, created_by INTEGER,
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS bans (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
            banned_by INTEGER, reason TEXT,
            ban_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            unban_date TIMESTAMP, is_active INTEGER DEFAULT 1
        )""",
        """CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
            message TEXT, status TEXT DEFAULT 'pending',
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS admin_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT, admin_id INTEGER,
            action TEXT, details TEXT,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS error_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT, error_type TEXT,
            error_message TEXT, url TEXT, user_id INTEGER,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY, value TEXT
        )""",
        """CREATE TABLE IF NOT EXISTS backups (
            id INTEGER PRIMARY KEY AUTOINCREMENT, filename TEXT,
            size INTEGER, created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_by INTEGER
        )""",
    ]
    
    for i, sql in enumerate(migrations):
        version = i + 1
        if version > current:
            try:
                cursor.execute(sql)
                cursor.execute("INSERT INTO schema_version (version) VALUES (?)", (version,))
                conn.commit()
            except Exception as e:
                pass  # Jadval mavjud bo'lsa
    
    conn.close()
    print("Migratsiyalar tayyor!")
