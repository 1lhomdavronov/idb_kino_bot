# services/__init__.py
from services.downloader import MediaDownloader, downloader, detect_platform
from services.flood import FloodProtection, flood
from services.queue import DownloadQueue, queue

__all__ = [
    "MediaDownloader", "downloader", "detect_platform",
    "FloodProtection", "flood",
    "DownloadQueue", "queue",
]