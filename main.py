"""
Guardian Bot — Entry Point
"""

import asyncio
import logging
import sys
import os
from datetime import datetime, timezone

# ── Fix Windows console encoding for emojis ───────────────
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    os.environ["PYTHONIOENCODING"] = "utf-8"

# ── Python 3.10+ asyncio compatibility fix ────────────────
try:
    loop = asyncio.get_event_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

from pyrogram import Client, filters, idle
from pyrogram.types import Message

from config import Config
from database.mongodb import Database
from handlers.start import register_start_handlers
from handlers.admin import register_admin_handlers
from handlers.owner import register_owner_handlers
from handlers.vc_guard import register_vc_handlers
from handlers.antispam import register_antispam_handlers
from handlers.logger import ActivityLogger
from utils.scheduler import start_scheduler

# ─── Logging Setup ────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler("guardian.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("GuardianBot")

BANNER = """
+===========================================================+
|          GUARDIAN BOT - Anti-Flood VC Protector           |
|         Professional Telegram Group Guard System          |
+===========================================================+
"""


def utcnow():
    """timezone-aware UTC datetime (Python 3.14 compatible)."""
    return datetime.now(timezone.utc)


async def main():
    print(BANNER)
    logger.info("[*] Guardian Bot starting up...")

    db = Database()
    await db.connect()
    logger.info("[+] MongoDB connected successfully")

    app = Client(
        "guardian_bot",
        api_id=Config.API_ID,
        api_hash=Config.API_HASH,
        bot_token=Config.BOT_TOKEN,
    )

    app.db = db
    app.start_time = utcnow()
    app.activity_logger = ActivityLogger(app, db)

    register_start_handlers(app)
    register_admin_handlers(app)
    register_owner_handlers(app)
    register_vc_handlers(app)
    register_antispam_handlers(app)

    logger.info("[+] All handlers registered")

    async with app:
        me = await app.get_me()
        logger.info(f"[+] Bot started: @{me.username} | ID: {me.id}")

        await start_scheduler(app)

        # Notify owner on startup
        try:
            await app.send_message(
                Config.OWNER_ID,
                f"**Guardian Bot is Online!**\n\n"
                f"Bot: @{me.username}\n"
                f"Started: `{utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC`\n"
                f"Status: All systems operational"
            )
        except Exception as e:
            logger.warning(f"Could not notify owner: {e}")

        await idle()

    logger.info("[*] Guardian Bot stopped.")


if __name__ == "__main__":
    asyncio.run(main())