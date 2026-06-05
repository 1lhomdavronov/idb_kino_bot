# handlers/__init__.py
from handlers.start import router as start_router
from handlers.user import router as user_router
from handlers.admin import router as admin_router
from handlers.download import router as download_router
from handlers.premium import router as premium_router
from handlers.referral import router as referral_router

routers = [
    start_router,
    user_router,
    admin_router,
    download_router,
    premium_router,
    referral_router,
]