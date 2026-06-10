"""
Guardian Bot — Utility Helpers
"""

import re
import logging
from datetime import datetime, timezone
from typing import Optional, Tuple

from pyrogram import Client
from pyrogram.types import Message, ChatMember
from pyrogram.enums import ChatMemberStatus

from config import Config

logger = logging.getLogger("GuardianUtils")


# ─── Permission Checks ────────────────────────────────────────────────────────

async def is_owner(user_id: int) -> bool:
    return user_id == Config.OWNER_ID


async def is_admin(client: Client, chat_id: int, user_id: int) -> bool:
    if user_id == Config.OWNER_ID:
        return True
    try:
        member: ChatMember = await client.get_chat_member(chat_id, user_id)
        return member.status in (
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.OWNER
        )
    except Exception:
        return False


async def is_group_owner(client: Client, chat_id: int, user_id: int) -> bool:
    try:
        member: ChatMember = await client.get_chat_member(chat_id, user_id)
        return member.status == ChatMemberStatus.OWNER
    except Exception:
        return False


async def bot_is_admin(client: Client, chat_id: int) -> bool:
    me = await client.get_me()
    return await is_admin(client, chat_id, me.id)


# ─── User Info Helpers ────────────────────────────────────────────────────────

def get_mention(user_id: int, name: str) -> str:
    return f"[{name}](tg://user?id={user_id})"


def get_user_link(user) -> str:
    name = f"{user.first_name or ''} {user.last_name or ''}".strip() or "Unknown"
    return f"[{name}](tg://user?id={user.id})"


async def extract_user_and_reason(
    client: Client, message: Message
) -> Tuple[Optional[int], Optional[str], Optional[str]]:
    """
    Returns (user_id, user_mention, reason) from a message.
    Works with reply, @username, or user_id.
    """
    reason = None
    user_id = None
    user_mention = None

    if message.reply_to_message and message.reply_to_message.from_user:
        user = message.reply_to_message.from_user
        user_id = user.id
        name = f"{user.first_name or ''} {user.last_name or ''}".strip() or "Unknown"
        user_mention = get_mention(user_id, name)
        args = message.text.split(None, 1)
        if len(args) > 1:
            reason = args[1]
    else:
        args = message.text.split(None, 2)
        if len(args) < 2:
            return None, None, None
        target = args[1]
        reason = args[2] if len(args) > 2 else None

        if target.isdigit():
            user_id = int(target)
        elif target.startswith("@"):
            try:
                user = await client.get_users(target)
                user_id = user.id
                name = f"{user.first_name or ''} {user.last_name or ''}".strip() or "Unknown"
                user_mention = get_mention(user_id, name)
            except Exception:
                return None, None, None
        else:
            return None, None, None

        if user_mention is None and user_id:
            user_mention = get_mention(user_id, str(user_id))

    return user_id, user_mention, reason


# ─── Time Helpers ─────────────────────────────────────────────────────────────

def uptime_string(start_time: datetime) -> str:
    now = datetime.utcnow()
    delta = now - start_time
    days = delta.days
    hours, rem = divmod(delta.seconds, 3600)
    minutes, seconds = divmod(rem, 60)
    parts = []
    if days:    parts.append(f"{days}d")
    if hours:   parts.append(f"{hours}h")
    if minutes: parts.append(f"{minutes}m")
    parts.append(f"{seconds}s")
    return " ".join(parts)


def format_timedelta(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        return f"{seconds // 60}m {seconds % 60}s"
    else:
        h = seconds // 3600
        m = (seconds % 3600) // 60
        return f"{h}h {m}m"


# ─── Spam Detection Helpers ───────────────────────────────────────────────────

LINK_PATTERN = re.compile(
    r"(https?://|t\.me/|@\w{4,}|telegram\.me/)",
    re.IGNORECASE
)

def contains_link(text: str) -> bool:
    return bool(LINK_PATTERN.search(text))


def is_arabic_spam(text: str) -> bool:
    """Detect if message is mostly Arabic/Farsi — common in spam floods."""
    if not text:
        return False
    arabic_chars = sum(1 for c in text if '\u0600' <= c <= '\u06FF')
    return arabic_chars / max(len(text), 1) > 0.6


def has_excessive_caps(text: str) -> bool:
    letters = [c for c in text if c.isalpha()]
    if len(letters) < 10:
        return False
    return sum(1 for c in letters if c.isupper()) / len(letters) > 0.7


def is_suspicious_name(name: str) -> bool:
    """Flag usernames/names typical of bot accounts."""
    if not name:
        return True
    suspicious_patterns = [
        r"^[A-Za-z]{2}\d{5,}$",           # ab12345
        r"^user\d+$",                       # user1234
        r"^\d{7,}$",                        # pure numbers
        r"^[A-Za-z]{1,2}[0-9]{6,}",        # a1234567
    ]
    for pat in suspicious_patterns:
        if re.match(pat, name, re.IGNORECASE):
            return True
    return False


# ─── Message Formatters ───────────────────────────────────────────────────────

def success(text: str) -> str:
    return f"✅ **Success**\n{text}"


def error(text: str) -> str:
    return f"❌ **Error**\n{text}"


def warning_msg(text: str) -> str:
    return f"⚠️ **Warning**\n{text}"


def info(text: str) -> str:
    return f"ℹ️ **Info**\n{text}"
