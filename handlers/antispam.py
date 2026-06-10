"""
Guardian Bot — Anti-Spam Handler
Message spam detection, link filtering, flood protection.
"""

import logging
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.errors import ChatAdminRequired, FloodWait

from config import Config
from utils.helpers import (
    is_admin, error, success, info, get_user_link,
    contains_link, has_excessive_caps, is_suspicious_name
)

logger = logging.getLogger("AntiSpam")


def register_antispam_handlers(app: Client):

    # ─── /antispam on|off ─────────────────────────────────────────────────────
    @app.on_message(filters.command("antispam") & filters.group)
    async def antispam_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        args = message.text.split()
        if len(args) < 2 or args[1].lower() not in ("on", "off"):
            group = await client.db.get_group(chat.id)
            status = "🟢 ON" if group and group.get("anti_spam") else "🔴 OFF"
            return await message.reply_text(f"🗑️ Anti-Spam: **{status}**\nUsage: `/antispam on/off`")

        new_val = args[1].lower() == "on"
        await client.db.update_group(chat.id, {"anti_spam": new_val})
        status_str = "🟢 ENABLED" if new_val else "🔴 DISABLED"
        await client.activity_logger.log(
            action=f"ANTI-SPAM {status_str}", chat_id=chat.id, chat_title=chat.title,
            user_id=user.id, user_name=user.first_name, level="ADMIN"
        )
        await message.reply_text(success(f"Anti-Spam **{status_str}**"))

    # ─── /antiflood on|off ────────────────────────────────────────────────────
    @app.on_message(filters.command("antiflood") & filters.group)
    async def antiflood_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        args = message.text.split()
        if len(args) < 2 or args[1].lower() not in ("on", "off"):
            group = await client.db.get_group(chat.id)
            status = "🟢 ON" if group and group.get("anti_flood") else "🔴 OFF"
            return await message.reply_text(f"🌊 Anti-Flood: **{status}**\nUsage: `/antiflood on/off`")

        new_val = args[1].lower() == "on"
        await client.db.update_group(chat.id, {"anti_flood": new_val})
        status_str = "🟢 ENABLED" if new_val else "🔴 DISABLED"
        await client.activity_logger.log(
            action=f"ANTI-FLOOD {status_str}", chat_id=chat.id, chat_title=chat.title,
            user_id=user.id, user_name=user.first_name, level="ADMIN"
        )
        await message.reply_text(success(f"Anti-Flood **{status_str}**"))

    # ─── /antilink on|off ─────────────────────────────────────────────────────
    @app.on_message(filters.command("antilink") & filters.group)
    async def antilink_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        args = message.text.split()
        if len(args) < 2 or args[1].lower() not in ("on", "off"):
            group = await client.db.get_group(chat.id)
            status = "🟢 ON" if group and group.get("anti_link") else "🔴 OFF"
            return await message.reply_text(f"🔗 Anti-Link: **{status}**\nUsage: `/antilink on/off`")

        new_val = args[1].lower() == "on"
        await client.db.update_group(chat.id, {"anti_link": new_val})
        status_str = "🟢 ENABLED" if new_val else "🔴 DISABLED"
        await client.activity_logger.log(
            action=f"ANTI-LINK {status_str}", chat_id=chat.id, chat_title=chat.title,
            user_id=user.id, user_name=user.first_name, level="ADMIN"
        )
        await message.reply_text(success(f"Anti-Link **{status_str}**"))

    # ─── /minage on|off ───────────────────────────────────────────────────────
    @app.on_message(filters.command("minage") & filters.group)
    async def minage_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        args = message.text.split()
        if len(args) < 2 or args[1].lower() not in ("on", "off"):
            group = await client.db.get_group(chat.id)
            status = "🟢 ON" if group and group.get("min_age_check") else "🔴 OFF"
            return await message.reply_text(
                f"🔞 New Account Filter: **{status}**\n"
                f"Filters accounts newer than {Config.MIN_ACCOUNT_AGE_DAYS} days.\n"
                f"Usage: `/minage on/off`"
            )

        new_val = args[1].lower() == "on"
        await client.db.update_group(chat.id, {"min_age_check": new_val})
        status_str = "🟢 ENABLED" if new_val else "🔴 DISABLED"
        await client.activity_logger.log(
            action=f"MIN AGE CHECK {status_str}", chat_id=chat.id, chat_title=chat.title,
            user_id=user.id, user_name=user.first_name, level="ADMIN"
        )
        await message.reply_text(success(f"New Account Filter **{status_str}**"))

    # ─── /floodaction kick|ban|mute ───────────────────────────────────────────
    @app.on_message(filters.command("floodaction") & filters.group)
    async def floodaction_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        args = message.text.split()
        valid = ("kick", "ban", "mute")
        if len(args) < 2 or args[1].lower() not in valid:
            group = await client.db.get_group(chat.id)
            current = group.get("flood_action", "kick") if group else "kick"
            return await message.reply_text(
                f"🎯 Current flood action: **{current.upper()}**\n"
                f"Usage: `/floodaction kick|ban|mute`"
            )

        action = args[1].lower()
        await client.db.update_group(chat.id, {"flood_action": action})
        await client.activity_logger.log(
            action=f"FLOOD ACTION SET TO {action.upper()}",
            chat_id=chat.id, chat_title=chat.title,
            user_id=user.id, user_name=user.first_name, level="ADMIN"
        )
        await message.reply_text(success(f"Flood action set to **{action.upper()}**"))

    # ─── /floodlimit [n] ──────────────────────────────────────────────────────
    @app.on_message(filters.command("floodlimit") & filters.group)
    async def floodlimit_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        args = message.text.split()
        if len(args) < 2 or not args[1].isdigit():
            return await message.reply_text(
                info(f"Current flood limit: **{Config.FLOOD_JOIN_LIMIT}** joins per {Config.JOIN_WINDOW}s\n"
                     f"Usage: `/floodlimit [number]`")
            )
        # Note: this sets a per-group override stored in DB
        limit = int(args[1])
        await client.db.update_group(chat.id, {"flood_join_limit": limit})
        await message.reply_text(success(f"Flood limit set to **{limit}** joins per {Config.JOIN_WINDOW}s"))

    # ─── Message spam detector ────────────────────────────────────────────────
    @app.on_message(filters.group & filters.text & ~filters.command(""))
    async def message_spam_check(client: Client, message: Message):
        if not message.from_user:
            return
        user = message.from_user
        chat = message.chat

        # Don't check admins
        if await is_admin(client, chat.id, user.id):
            return

        group = await client.db.get_group(chat.id)
        if not group:
            return

        text = message.text or ""

        # ── Anti-link check ───────────────────────────────────────────────────
        if group.get("anti_link") and contains_link(text):
            try:
                await message.delete()
                warn_count = await client.db.add_warning(
                    chat.id, user.id, "Sent a link", client.me.id
                )
                warn_limit = group.get("warn_limit", 3)
                await message.reply_text(
                    f"🔗 {get_user_link(user)}, links are not allowed!\n"
                    f"⚠️ Warning **{warn_count}/{warn_limit}**"
                )
                await client.activity_logger.log(
                    action="LINK DELETED", chat_id=chat.id, chat_title=chat.title,
                    target_id=user.id, target_name=user.first_name,
                    details="User sent a link", level="SPAM"
                )
                if warn_count >= warn_limit:
                    await _auto_punish(client, chat, user, group, "Exceeded warning limit (links)")
            except Exception:
                pass
            return

        # ── Message flood check ───────────────────────────────────────────────
        if group.get("anti_spam"):
            msg_count = await client.db.record_message(
                chat.id, user.id, Config.SPAM_WINDOW
            )
            spam_limit = group.get("spam_msg_limit", Config.SPAM_MSG_LIMIT)
            if msg_count >= spam_limit:
                try:
                    await message.delete()
                    warn_count = await client.db.add_warning(
                        chat.id, user.id, "Message flooding", client.me.id
                    )
                    warn_limit = group.get("warn_limit", 3)
                    await message.reply_text(
                        f"🗑️ {get_user_link(user)}, slow down! You're sending too fast.\n"
                        f"⚠️ Warning **{warn_count}/{warn_limit}**"
                    )
                    await client.activity_logger.log(
                        action="SPAM FLOOD DETECTED", chat_id=chat.id, chat_title=chat.title,
                        target_id=user.id, target_name=user.first_name,
                        details=f"{msg_count} messages in {Config.SPAM_WINDOW}s", level="SPAM"
                    )
                    if warn_count >= warn_limit:
                        await _auto_punish(client, chat, user, group, "Exceeded warning limit (spam)")
                except Exception:
                    pass
                return

        # ── Excessive caps check ──────────────────────────────────────────────
        if group.get("anti_spam") and has_excessive_caps(text) and len(text) > 20:
            try:
                await message.delete()
                await message.reply_text(
                    f"🔤 {get_user_link(user)}, please don't use excessive CAPS."
                )
            except Exception:
                pass


async def _auto_punish(client: Client, chat, user, group: dict, reason: str):
    """Apply punishment when warn limit is exceeded."""
    action = group.get("spam_action", "kick")
    name = f"{user.first_name or ''} {user.last_name or ''}".strip()
    try:
        if action == "ban":
            await client.ban_chat_member(chat.id, user.id)
            await client.send_message(
                chat.id,
                f"🔨 {get_user_link(user)} has been **banned**.\n📝 Reason: {reason}"
            )
        elif action == "kick":
            await client.ban_chat_member(chat.id, user.id)
            await client.unban_chat_member(chat.id, user.id)
            await client.send_message(
                chat.id,
                f"👢 {get_user_link(user)} has been **kicked**.\n📝 Reason: {reason}"
            )
        elif action == "mute":
            from pyrogram.types import ChatPermissions
            await client.restrict_chat_member(
                chat.id, user.id,
                ChatPermissions(can_send_messages=False)
            )
            await client.send_message(
                chat.id,
                f"🔇 {get_user_link(user)} has been **muted**.\n📝 Reason: {reason}"
            )
        await client.db.clear_warnings(chat.id, user.id)
        await client.activity_logger.log(
            action=f"AUTO {action.upper()} (WARN LIMIT)",
            chat_id=chat.id, chat_title=chat.title,
            target_id=user.id, target_name=name,
            details=reason, level=action.upper()
        )
    except (ChatAdminRequired, FloodWait) as e:
        logger.warning(f"Auto-punish failed for {user.id}: {e}")
