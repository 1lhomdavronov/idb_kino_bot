# services/downloader.py
import asyncio
import os
import uuid
import logging
from typing import Optional, Dict

import yt_dlp

import config

try:
    import imageio_ffmpeg
except ImportError:
    imageio_ffmpeg = None

logger = logging.getLogger(__name__)


class MediaDownloader:
    """Media yuklash xizmati"""
    
    def __init__(self):
        os.makedirs(config.DOWNLOAD_FOLDER, exist_ok=True)
        self.ffmpeg_location = self._detect_ffmpeg()

    def _detect_ffmpeg(self) -> Optional[str]:
        if imageio_ffmpeg:
            try:
                return imageio_ffmpeg.get_ffmpeg_exe()
            except Exception:
                return None
        return None
    
    def _get_opts(self, output_path: str, fmt: str = "video", 
                  quality: str = None, audio_fmt: str = "mp3") -> Dict:
        """yt-dlp sozlamalari"""
        
        if fmt in ["audio", "music"]:
            codec = {"mp3": "mp3", "m4a": "m4a", "wav": "wav"}.get(audio_fmt, "mp3")
            return {
                'format': 'bestaudio/best',
                'outtmpl': output_path,
                **({'ffmpeg_location': self.ffmpeg_location} if self.ffmpeg_location else {}),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': codec,
                    'preferredquality': '192',
                }],
                'quiet': True,
                'no_warnings': True,
            }
        elif fmt == "image":
            return {
                'format': 'best[ext=jpg]/best[ext=png]/best',
                'outtmpl': output_path,
                'quiet': True,
                'no_warnings': True,
            }
        elif quality and quality in config.YOUTUBE_FORMATS:
            return {
                'format': config.YOUTUBE_FORMATS[quality],
                'outtmpl': output_path,
                'merge_output_format': 'mp4',
                'quiet': True,
                'no_warnings': True,
            }
        else:
            return {
                'format': 'best[height<=1080]',
                'outtmpl': output_path,
                'merge_output_format': 'mp4',
                'quiet': True,
                'no_warnings': True,
            }
    
    async def get_info(self, url: str) -> Optional[Dict]:
        """Media haqida ma'lumot olish"""
        try:
            info = await asyncio.to_thread(self._extract_info, url)
            
            available_formats = []
            if any(d in url.lower() for d in ['youtube.com', 'youtu.be']):
                heights = set()
                for f in info.get('formats', []):
                    h = f.get('height')
                    if h and h not in heights:
                        heights.add(h)
                available_formats = sorted(
                    [f"{h}p" for h in heights], 
                    key=lambda x: int(x[:-1]), 
                    reverse=True
                )
            
            return {
                'title': info.get('title', 'Nomsiz'),
                'duration': info.get('duration', 0),
                'thumbnail': info.get('thumbnail', ''),
                'uploader': info.get('uploader', 'Nomalum'),
                'view_count': info.get('view_count', 0),
                'is_video': info.get('vcodec') != 'none' if info.get('vcodec') else True,
                'available_formats': available_formats,
            }
        except Exception as e:
            logger.error(f"Info olishda xatolik: {e}")
            return None
    
    async def download(self, url: str, fmt: str = "video", 
                       quality: str = None, audio_fmt: str = "mp3") -> Optional[str]:
        """Media yuklash"""
        try:
            fname = uuid.uuid4().hex[:10]
            output = os.path.join(config.DOWNLOAD_FOLDER, f"{fname}.%(ext)s")
            opts = self._get_opts(output, fmt, quality, audio_fmt)

            await asyncio.to_thread(self._download_sync, url, opts)
            
            for file in os.listdir(config.DOWNLOAD_FOLDER):
                if file.startswith(fname):
                    return os.path.join(config.DOWNLOAD_FOLDER, file)
            
            return None
        except Exception as e:
            logger.error(f"Yuklashda xatolik: {e}")
            raise

    def _extract_info(self, url: str) -> Dict:
        opts = {'quiet': True, 'no_warnings': True, 'extract_flat': False}
        with yt_dlp.YoutubeDL(opts) as ydl:
            return ydl.extract_info(url, download=False)

    def _download_sync(self, url: str, opts: Dict):
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
    
    def cleanup(self, path: str):
        """Vaqtinchalik faylni o'chirish"""
        try:
            if os.path.exists(path):
                os.remove(path)
        except:
            pass


def detect_platform(url: str) -> str:
    """Havola qaysi platformaga tegishli ekanligini aniqlash"""
    platforms = {
        'instagram.com': 'instagram',
        'tiktok.com': 'tiktok',
        'vm.tiktok.com': 'tiktok',
        'youtube.com': 'youtube',
        'youtu.be': 'youtube',
        'twitter.com': 'twitter',
        'x.com': 'twitter',
        'facebook.com': 'facebook',
        'fb.com': 'facebook',
        'fb.watch': 'facebook',
        'pinterest.com': 'pinterest',
        'pin.it': 'pinterest',
        'likee.video': 'likee',
        'snapchat.com': 'snapchat',
        'vk.com': 'vk',
        'reddit.com': 'reddit',
        'threads.net': 'threads',
    }
    
    url_lower = url.lower()
    
    for domain, platform in platforms.items():
        if domain in url_lower:
            return platform
    
    return 'generic'


# Global instance
downloader = MediaDownloader()
