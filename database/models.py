# database/models.py
from dataclasses import dataclass, field
from typing import Optional

@dataclass
class User:
    user_id: int
    first_name: str
    username: Optional[str] = None
    language: str = "uz"
    joined_date: Optional[str] = None
    total_downloads: int = 0
    video_downloads: int = 0
    audio_downloads: int = 0
    image_downloads: int = 0
    referral_count: int = 0
    referred_by: Optional[int] = None
    is_premium: bool = False
    premium_until: Optional[str] = None
    is_banned: bool = False
    ban_reason: Optional[str] = None
    banned_until: Optional[str] = None
    warnings: int = 0

@dataclass
class Admin:
    admin_id: int
    role: str = "admin"
    permissions: dict = field(default_factory=dict)
    added_by: Optional[int] = None
    added_date: Optional[str] = None

@dataclass
class Download:
    id: Optional[int] = None
    user_id: int = 0
    url: str = ""
    platform: str = ""
    type: str = ""
    quality: Optional[str] = None
    file_size: int = 0
    downloaded_date: Optional[str] = None

@dataclass
class PremiumRequest:
    id: Optional[int] = None
    user_id: int = 0
    plan: str = ""
    amount: int = 0
    status: str = "pending"
    request_date: Optional[str] = None
    processed_by: Optional[int] = None
    processed_date: Optional[str] = None

@dataclass
class Referral:
    id: Optional[int] = None
    referrer_id: int = 0
    referred_id: int = 0
    date: Optional[str] = None
    reward_given: bool = False

@dataclass
class Advertisement:
    id: Optional[int] = None
    text: str = ""
    type: str = "timed"
    interval_count: int = 5
    show_count: int = 0
    max_shows: Optional[int] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_active: bool = True
    created_by: Optional[int] = None
    created_date: Optional[str] = None

@dataclass
class Ban:
    id: Optional[int] = None
    user_id: int = 0
    banned_by: Optional[int] = None
    reason: str = ""
    ban_date: Optional[str] = None
    unban_date: Optional[str] = None
    is_active: bool = True

@dataclass
class Report:
    id: Optional[int] = None
    user_id: int = 0
    message: str = ""
    status: str = "pending"
    date: Optional[str] = None

@dataclass
class AdminAction:
    id: Optional[int] = None
    admin_id: int = 0
    action: str = ""
    details: str = ""
    date: Optional[str] = None

@dataclass
class ErrorLog:
    id: Optional[int] = None
    error_type: str = ""
    error_message: str = ""
    url: str = ""
    user_id: Optional[int] = None
    date: Optional[str] = None

@dataclass
class Backup:
    id: Optional[int] = None
    filename: str = ""
    size: int = 0
    created_date: Optional[str] = None
    created_by: Optional[int] = None