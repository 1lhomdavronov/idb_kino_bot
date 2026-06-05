# main.py
import asyncio
import logging
import os
import shutil
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import config
from database import db, run_migrations
from handlers import routers
from middleware import SubscriptionMiddleware, BanMiddleware, FloodMiddleware

# ============ LOG ============
os.makedirs(config.LOGS_FOLDER, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(os.path.join(config.LOGS_FOLDER, "bot.log"), encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# ============ BOT ============
bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ============ MIDDLEWARE ============
dp.message.middleware(BanMiddleware())
dp.message.middleware(SubscriptionMiddleware())
dp.message.middleware(FloodMiddleware())

dp.callback_query.middleware(BanMiddleware())

# ============ ROUTERS ============
for router in routers:
    dp.include_router(router)

# ============ SCHEDULER ============
scheduler = AsyncIOScheduler()

async def check_expired_premiums():
    """Premium muddati tugaganlarni tekshirish (har soat)"""
    count = db.check_expired_premiums()
    if count > 0:
        logger.info(f"{count} ta premium muddati tugadi")

async def auto_backup():
    """Avtomatik backup (har kuni 00:00)"""
    os.makedirs(config.BACKUP_FOLDER, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"auto_backup_{ts}.db"
    fpath = os.path.join(config.BACKUP_FOLDER, fname)
    shutil.copy2(config.DATABASE_PATH, fpath)
    size = os.path.getsize(fpath)
    db.add_backup(fname, size)
    logger.info(f"Avtomatik backup: {fname} ({size} bytes)")
    
    # 7 kundan eski backuplarni o'chirish
    backups = db.get_backups()
    cutoff = (datetime.now() - timedelta(days=7)).isoformat()
    for backup in backups:
        if backup["created_date"] < cutoff:
            path = os.path.join(config.BACKUP_FOLDER, backup["filename"])
            if os.path.exists(path):
                os.remove(path)
            logger.info(f"Eski backup o'chirildi: {backup['filename']}")

async def check_ads_expiry():
    """Vaqti tugagan reklamalarni o'chirish"""
    ads = db.get_active_ads()
    for ad in ads:
        if ad["type"] == "timed" and ad["end_date"]:
            if datetime.fromisoformat(ad["end_date"]) < datetime.now():
                db.deactivate_ad(ad["id"])
                logger.info(f"Reklama #{ad['id']} muddati tugadi")

# ============ ON_STARTUP ============
async def on_startup():
    """Bot ishga tushganda"""
    logger.info("🤖 Bot ishga tushmoqda...")
    
    # Papkalarni yaratish
    os.makedirs(config.DOWNLOAD_FOLDER, exist_ok=True)
    os.makedirs(config.DATA_FOLDER, exist_ok=True)
    os.makedirs(config.BACKUP_FOLDER, exist_ok=True)
    os.makedirs(config.LOGS_FOLDER, exist_ok=True)
    
    # Migratsiyalar
    run_migrations()
    logger.info("✅ Ma'lumotlar bazasi tayyor!")
    
    # Scheduler
    scheduler.add_job(check_expired_premiums, 'interval', hours=1, id='check_premiums')
    scheduler.add_job(auto_backup, 'cron', hour=0, minute=0, id='auto_backup')
    scheduler.add_job(check_ads_expiry, 'interval', minutes=30, id='check_ads')
    scheduler.start()
    logger.info("✅ Scheduler ishga tushdi!")
    
    # Webhook
    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("✅ Bot tayyor!")

# ============ ON_SHUTDOWN ============
async def on_shutdown():
    """Bot to'xtaganda"""
    logger.info("👋 Bot to'xtatilmoqda...")
    scheduler.shutdown()
    db.close()
    logger.info("✅ To'xtatildi!")

# ============ MAIN ============
async def main():
    await on_startup()
    try:
        await dp.start_polling(bot)
    finally:
        await on_shutdown()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Ctrl+C bilan to'xtatildi!")
    except Exception as e:
        logger.error(f"❌ Xatolik: {e}")