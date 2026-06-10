"""
Guardian Bot — Background Scheduler
Periodic tasks: cleanup, health checks, stats updates.
"""

import asyncio
import logging
from datetime import datetime, timedelta

from pyrogram import Client
from config import Config

logger = logging.getLogger("Scheduler")


async def cleanup_task(app: Client):
    """Runs every hour: cleans expired flood data, logs summary."""
    while True:
        try:
            await asyncio.sleep(3600)
            # TTL indexes handle most cleanup automatically
            # but we can add manual cleanup here if needed
            logger.info("🧹 Hourly cleanup task ran")
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Cleanup task error: {e}")


async def health_check_task(app: Client):
    """Runs every 6 hours: sends health ping to log channel."""
    while True:
        try:
            await asyncio.sleep(21600)
            stats = await app.db.get_stats()
            uptime = (datetime.utcnow() - app.start_time)
            days = uptime.days
            hours = uptime.seconds // 3600

            if Config.LOG_CHANNEL:
                await app.send_message(
                    Config.LOG_CHANNEL,
                    f"💚 **Guardian Bot — Health Check**\n\n"
                    f"⏱️ Uptime: `{days}d {hours}h`\n"
                    f"🏠 Groups: `{stats['groups']}`\n"
                    f"👥 Users: `{stats['users']}`\n"
                    f"📋 Total Logs: `{stats['logs']}`\n"
                    f"🔨 Total Bans: `{stats['total_bans']}`\n"
                    f"🕐 `{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC`"
                )
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Health check error: {e}")


async def start_scheduler(app: Client):
    """Start all background tasks."""
    asyncio.create_task(cleanup_task(app))
    asyncio.create_task(health_check_task(app))
    logger.info("✅ Background scheduler started")
