# database/__init__.py
from database.db import Database, db
from database.models import User, Admin, Download, PremiumRequest, Referral, Advertisement
from database.migrations import run_migrations