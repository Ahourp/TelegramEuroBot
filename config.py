"""
Euro Exchange Bot
Configuration File
"""

import os
from pathlib import Path

# -----------------------------
# Project Root
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent

# -----------------------------
# Telegram
# -----------------------------
import os
from dotenv import load_dotenv
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

# -----------------------------
# Database
# -----------------------------

DB_FILE = BASE_DIR / "eurobot.db"

# -----------------------------
# Logging
# -----------------------------

LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(
    exist_ok=True
)

LOG_FILE = LOG_DIR / "bot.log"

LOG_LEVEL = "INFO"

# -----------------------------
# Offer Status
# -----------------------------

STATUS_OPEN = "open"

STATUS_CLOSED = "closed"

STATUS_CANCELLED = "cancelled"

STATUS_RESERVED = "reserved"

# -----------------------------
# Request Status
# -----------------------------

REQUEST_PENDING = "pending"

REQUEST_ACCEPTED = "accepted"

REQUEST_REJECTED = "rejected"

# -----------------------------
# Settings Keys
# -----------------------------

SETTING_CHANNEL = "channel"

# -----------------------------
# Messages
# -----------------------------

BOT_NAME = "Euro Exchange Bot"

START_TEXT = """
👋 به ربات خرید و فروش یورو خوش آمدید.

از طریق این ربات می‌توانید
آفرهای خرید و فروش را مدیریت کنید.
"""

# -----------------------------
# Validation
# -----------------------------

MIN_AMOUNT = 1

MAX_AMOUNT = 100000000

MAX_CITY_LENGTH = 100

MAX_RATE_LENGTH = 100

# -----------------------------
# Security
# -----------------------------

ENABLE_ADMIN_LOGGING = True

ENABLE_ERROR_LOGGING = True

# -----------------------------
# Development
# -----------------------------

DEBUG = False
