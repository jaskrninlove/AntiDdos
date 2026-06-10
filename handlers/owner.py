"""
Guardian Bot — Owner Commands Handler
broadcast, gban, gunban, botstats, allgroups, allusers, setlimit, restart
All commands restricted to OWNER_ID only.
"""

import asyncio
import logging
from datetime import datetime

from pyrogram import Client, filters
from pyrogram.types import Message

from config import Config
from utils.helpers import is_owner, error, success, info, get_user_link, extract_user_and_reason

logger = logging.getLogger("OwnerHandler")


def owner_only(func):
    """Decorator: silently ignore non-owners."""
    async def wrapper(client: Client, message: Message):
        if not await is_owner(message.from_user.id):
            return await message.reply_text(error("👑 Owner only command."))
        return await func(client, message)
    wrapper.__name__ = func.__name__
    return wrapper


def register_owner_handlers(app: Client):

    # ─── /broadcast ───────────────────────────────────────────────────────────
    @app.on_message(filters.command("broadcast") & filters.private)
    @owner_only
    async def broadcast_cmd(client: Client, message: Message):
        args = message.text.split(None, 1)
        if len(args) < 2:
            return await message.reply_text(info("Usage: `/broadcast [message]`"))

        text = args[1]
        groups = await client.db.get_all_groups()
        sent = 0
        failed = 0

        status_msg = await message.reply_text(f"📢 Broadcasting to {len(groups)} groups...")

        for group in groups:
            try:
                await client.send_message(group["chat_id"], f"📢 **Announcement**\n\n{text}")
                sent += 1
                await asyncio.sleep(0.1)  # Rate limit
            except Exception as e:
                failed += 1
                logger.warning(f"Broadcast failed for {group['chat_id']}: {e}")

        await client.activity_logger.log(
            action="BROADCAST SENT",
            user_id=message.from_user.id,
            user_name=message.from_user.first_name,
            details=f"Sent: {sent} | Failed: {failed}",
            level="OWNER"
        )
        await status_msg.edit_text(
            f"📢 **Broadcast Complete**\n\n"
            f"✅ Sent: **{sent}**\n"
            f"❌ Failed: **{failed}**\n"
            f"📊 Total: **{len(groups)}**"
        )

    # ─── /gban (Global Ban) ───────────────────────────────────────────────────
    @app.on_message(filters.command("gban"))
    @owner_only
    async def gban_cmd(client: Client, message: Message):
        target_id, target_mention, reason = await extract_user_and_reason(client, message)
        if not target_id:
            return await message.reply_text(info("Usage: `/gban @user [reason]` or reply."))

        if target_id == Config.OWNER_ID:
            return await message.reply_text(error("Cannot global-ban the owner."))

        reason = reason or "No reason provided"
        await client.db.global_ban(target_id, reason, message.from_user.id)

        # Enforce in all groups
        groups = await client.db.get_all_groups()
        enforced = 0
        for group in groups:
            try:
                await client.ban_chat_member(group["chat_id"], target_id)
                enforced += 1
                await asyncio.sleep(0.05)
            except Exception:
                pass

        await client.activity_logger.log(
            action="GLOBAL BAN",
            user_id=message.from_user.id,
            user_name=message.from_user.first_name,
            target_id=target_id,
            details=f"Reason: {reason} | Enforced in {enforced} groups",
            level="BAN"
        )
        await message.reply_text(
            f"🌐🔨 **Global Ban Executed**\n\n"
            f"👤 User: {target_mention}\n"
            f"📝 Reason: {reason}\n"
            f"🏠 Enforced in: **{enforced}** groups"
        )

    # ─── /gunban (Global Unban) ───────────────────────────────────────────────
    @app.on_message(filters.command("gunban"))
    @owner_only
    async def gunban_cmd(client: Client, message: Message):
        target_id, target_mention, _ = await extract_user_and_reason(client, message)
        if not target_id:
            return await message.reply_text(info("Usage: `/gunban @user` or reply."))

        await client.db.global_unban(target_id)
        await client.activity_logger.log(
            action="GLOBAL UNBAN",
            user_id=message.from_user.id,
            user_name=message.from_user.first_name,
            target_id=target_id,
            level="OWNER"
        )
        await message.reply_text(success(f"{target_mention} has been globally unbanned."))

    # ─── /botstats ────────────────────────────────────────────────────────────
    @app.on_message(filters.command("botstats"))
    @owner_only
    async def botstats_cmd(client: Client, message: Message):
        from utils.helpers import uptime_string
        stats = await client.db.get_stats()
        uptime = uptime_string(client.start_time)

        await message.reply_text(
            f"📊 **Guardian Bot — Full Stats**\n"
            f"{'─' * 32}\n"
            f"⏱️ Uptime: **{uptime}**\n"
            f"🏠 Groups: **{stats['groups']}**\n"
            f"👥 Users: **{stats['users']}**\n"
            f"🔨 Total Bans: **{stats['total_bans']}**\n"
            f"⚠️ Total Warnings: **{stats['total_warnings']}**\n"
            f"🎙️ VC Sessions Logged: **{stats['vc_sessions']}**\n"
            f"📋 Activity Log Entries: **{stats['logs']}**\n"
            f"{'─' * 32}\n"
            f"🕐 `{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}`"
        )

    # ─── /allgroups ───────────────────────────────────────────────────────────
    @app.on_message(filters.command("allgroups"))
    @owner_only
    async def allgroups_cmd(client: Client, message: Message):
        groups = await client.db.get_all_groups()
        if not groups:
            return await message.reply_text(info("No groups found."))

        lines = [f"🏠 **All Groups ({len(groups)})**\n{'─' * 28}"]
        for i, g in enumerate(groups, 1):
            added = g.get("added_at", "?")
            if hasattr(added, "strftime"):
                added = added.strftime("%Y-%m-%d")
            guard = "🟢" if g.get("vc_guard") else "🔴"
            lines.append(
                f"`{i}.` {guard} **{g.get('title','Unknown')}**\n"
                f"    ID: `{g['chat_id']}` | Added: `{added}`"
            )
            if i >= 30:
                lines.append(f"_...and {len(groups) - 30} more_")
                break

        # Split if too long
        full_text = "\n".join(lines)
        if len(full_text) > 4000:
            for chunk_start in range(0, len(full_text), 4000):
                await message.reply_text(full_text[chunk_start:chunk_start+4000])
        else:
            await message.reply_text(full_text)

    # ─── /allusers ────────────────────────────────────────────────────────────
    @app.on_message(filters.command("allusers"))
    @owner_only
    async def allusers_cmd(client: Client, message: Message):
        count = await client.db.get_user_count()
        gbanned = await client.db.users.count_documents({"is_banned": True})
        await message.reply_text(
            f"👥 **User Stats**\n\n"
            f"Total Users: **{count}**\n"
            f"Globally Banned: **{gbanned}**"
        )

    # ─── /alllogs ─────────────────────────────────────────────────────────────
    @app.on_message(filters.command("alllogs"))
    @owner_only
    async def alllogs_cmd(client: Client, message: Message):
        from database.mongodb import DESCENDING
        logs = await client.db.activity_logs.find().sort(
            "timestamp", DESCENDING
        ).limit(20).to_list(None)

        if not logs:
            return await message.reply_text(info("No logs found."))

        ICONS = {"BAN": "🔨", "KICK": "👢", "WARN": "⚠️", "SPAM": "🗑️",
                 "FLOOD": "🌊", "VC": "🎙️", "ADMIN": "🛡️", "SYSTEM": "⚙️",
                 "OWNER": "👑", "INFO": "ℹ️"}
        lines = ["📋 **Global Activity Log (last 20)**\n" + "─" * 28]
        for log in logs:
            ts = log["timestamp"].strftime("%m/%d %H:%M")
            icon = ICONS.get(log.get("level", "INFO"), "📋")
            cid = log.get("chat_id", "DM")
            lines.append(f"`{ts}` {icon} **{log['action']}** — `{cid}`")
            if log.get("details"):
                lines.append(f"   ↳ _{log['details']}_")

        await message.reply_text("\n".join(lines))

    # ─── /setlimit ────────────────────────────────────────────────────────────
    @app.on_message(filters.command("setlimit"))
    @owner_only
    async def setlimit_cmd(client: Client, message: Message):
        args = message.text.split()
        valid = {
            "flood": "FLOOD_JOIN_LIMIT",
            "window": "JOIN_WINDOW",
            "spam": "SPAM_MSG_LIMIT",
            "spamwindow": "SPAM_WINDOW",
            "minage": "MIN_ACCOUNT_AGE_DAYS",
        }
        if len(args) < 3 or args[1].lower() not in valid or not args[2].isdigit():
            keys = " | ".join(valid.keys())
            return await message.reply_text(
                info(f"Usage: `/setlimit [setting] [value]`\n\nSettings: `{keys}`")
            )

        setting = args[1].lower()
        value = int(args[2])
        attr = valid[setting]
        setattr(Config, attr, value)

        await client.activity_logger.log(
            action=f"CONFIG CHANGED: {attr} = {value}",
            user_id=message.from_user.id,
            user_name=message.from_user.first_name,
            level="OWNER"
        )
        await message.reply_text(success(f"`{attr}` set to **{value}**"))

    # ─── /restart ─────────────────────────────────────────────────────────────
    @app.on_message(filters.command("restart"))
    @owner_only
    async def restart_cmd(client: Client, message: Message):
        await message.reply_text("🔄 Restarting Guardian Bot...")
        await client.activity_logger.log(
            action="BOT RESTART",
            user_id=message.from_user.id,
            user_name=message.from_user.first_name,
            level="OWNER"
        )
        import os, sys
        os.execl(sys.executable, sys.executable, *sys.argv)
