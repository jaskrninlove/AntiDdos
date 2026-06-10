"""
Guardian Bot — Configuration
Fill in your values before deploying.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ── Telegram API ──────────────────────────────────────────
    API_ID: int = int(os.getenv("API_ID", "0"))
    API_HASH: str = os.getenv("API_HASH", "")
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")

    # ── Owner & Support ───────────────────────────────────────
    OWNER_ID: int = int(os.getenv("OWNER_ID", "0"))
    SUPPORT_USERNAME: str = os.getenv("SUPPORT_USERNAME", "YourSupport")
    BOT_USERNAME: str = os.getenv("BOT_USERNAME", "YourGuardBot")

    # ── MongoDB ───────────────────────────────────────────────
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    DB_NAME: str = os.getenv("DB_NAME", "guardian_bot")

    # ── Log Channel (where all activity logs go) ──────────────
    LOG_CHANNEL: int = int(os.getenv("LOG_CHANNEL", "0"))

    # ── Bot Start Image URL ───────────────────────────────────
    START_IMAGE: str = os.getenv(
        "START_IMAGE",
        "https://i.pinimg.com/736x/ed/c7/80/edc7806ff87affb709a5680f0c3f8447.jpg"  # replace with your image
    )

    # ── Anti-Flood Thresholds ─────────────────────────────────
    # How many joins in JOIN_WINDOW seconds triggers flood alert
    FLOOD_JOIN_LIMIT: int = int(os.getenv("FLOOD_JOIN_LIMIT", "5"))
    JOIN_WINDOW: int = int(os.getenv("JOIN_WINDOW", "10"))       # seconds

    # Messages per SPAM_WINDOW seconds = spam
    SPAM_MSG_LIMIT: int = int(os.getenv("SPAM_MSG_LIMIT", "8"))
    SPAM_WINDOW: int = int(os.getenv("SPAM_WINDOW", "5"))        # seconds

    # ── Account Age Filter ────────────────────────────────────
    # Accounts newer than this (days) get flagged/kicked when guard is on
    MIN_ACCOUNT_AGE_DAYS: int = int(os.getenv("MIN_ACCOUNT_AGE_DAYS", "30"))

    # ── VC Guard ──────────────────────────────────────────────
    # Max users allowed in VC (0 = unlimited)
    VC_USER_LIMIT: int = int(os.getenv("VC_USER_LIMIT", "0"))
