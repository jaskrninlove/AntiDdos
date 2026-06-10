"""
Guardian Bot — Activity Logger
Sends formatted log messages to the owner's log channel.
"""

import logging
from datetime import datetime
from pyrogram import Client
from config import Config

logger = logging.getLogger("ActivityLogger")

LEVEL_EMOJI = {
    "INFO":    "ℹ️",
    "WARN":    "⚠️",
    "ALERT":   "🚨",
    "BAN":     "🔨",
    "KICK":    "👢",
    "FLOOD":   "🌊",
    "VC":      "🎙️",
    "SPAM":    "🗑️",
    "SYSTEM":  "⚙️",
    "OWNER":   "👑",
    "ADMIN":   "🛡️",
}


class ActivityLogger:
    def __init__(self, app: Client, db):
        self.app = app
        self.db = db

    async def log(
        self,
        action: str,
        chat_id: int = None,
        chat_title: str = None,
        user_id: int = None,
        user_name: str = None,
        target_id: int = None,
        target_name: str = None,
        details: str = None,
        level: str = "INFO",
    ):
        # Save to DB
        if chat_id:
            await self.db.log_activity(
                chat_id=chat_id,
                action=action,
                user_id=user_id,
                target_id=target_id,
                details=details,
                level=level,
            )

        # Send to log channel
        if Config.LOG_CHANNEL:
            emoji = LEVEL_EMOJI.get(level, "📋")
            now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

            lines = [
                f"{emoji} **{level} — {action}**",
                f"━━━━━━━━━━━━━━━━━━━━━",
            ]
            if chat_title or chat_id:
                lines.append(f"🏠 **Group:** {chat_title or 'Unknown'} (`{chat_id}`)")
            if user_name or user_id:
                lines.append(f"👤 **By:** {user_name or 'Unknown'} (`{user_id}`)")
            if target_name or target_id:
                lines.append(f"🎯 **Target:** {target_name or 'Unknown'} (`{target_id}`)")
            if details:
                lines.append(f"📝 **Details:** {details}")
            lines.append(f"🕐 **Time:** `{now} UTC`")

            text = "\n".join(lines)
            try:
                await self.app.send_message(Config.LOG_CHANNEL, text)
            except Exception as e:
                logger.warning(f"Failed to send log: {e}")
