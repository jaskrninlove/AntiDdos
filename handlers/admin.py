"""
Guardian Bot — Admin Commands Handler
ban, kick, mute, unmute, warn, clearwarns, purge, lock, unlock, guardstatus, logs
"""

import logging
from pyrogram import Client, filters
from pyrogram.types import (
    Message, ChatPermissions, InlineKeyboardMarkup, InlineKeyboardButton
)
from pyrogram.errors import ChatAdminRequired, UserAdminInvalid, FloodWait

from config import Config
from utils.helpers import (
    is_admin, is_owner, error, success, info, warning_msg,
    get_user_link, get_mention, extract_user_and_reason
)

logger = logging.getLogger("AdminHandler")

ALL_PERMS_ON = ChatPermissions(
    can_send_messages=True,
    can_send_media_messages=True,
    can_send_other_messages=True,
    can_add_web_page_previews=True,
)
ALL_PERMS_OFF = ChatPermissions(
    can_send_messages=False,
    can_send_media_messages=False,
    can_send_other_messages=False,
    can_add_web_page_previews=False,
)


def register_admin_handlers(app: Client):

    # ─── /ban ─────────────────────────────────────────────────────────────────
    @app.on_message(filters.command("ban") & filters.group)
    async def ban_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        target_id, target_mention, reason = await extract_user_and_reason(client, message)
        if not target_id:
            return await message.reply_text(info("Usage: `/ban @user [reason]` or reply to a message."))

        if target_id == Config.OWNER_ID:
            return await message.reply_text(error("Can't ban the bot owner! 👑"))

        reason = reason or "No reason provided"
        try:
            await client.ban_chat_member(chat.id, target_id)
            await client.db.add_ban(chat.id, target_id, reason, user.id)
            await client.activity_logger.log(
                action="BAN", chat_id=chat.id, chat_title=chat.title,
                user_id=user.id, user_name=user.first_name,
                target_id=target_id, target_name=str(target_id),
                details=f"Reason: {reason}", level="BAN"
            )
            await message.reply_text(
                f"🔨 **Banned!**\n\n"
                f"👤 User: {target_mention}\n"
                f"📝 Reason: {reason}\n"
                f"🛡️ By: {get_user_link(user)}"
            )
        except (ChatAdminRequired, UserAdminInvalid):
            await message.reply_text(error("I don't have permission to ban that user."))

    # ─── /unban ───────────────────────────────────────────────────────────────
    @app.on_message(filters.command("unban") & filters.group)
    async def unban_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        target_id, target_mention, _ = await extract_user_and_reason(client, message)
        if not target_id:
            return await message.reply_text(info("Usage: `/unban @user` or reply."))

        try:
            await client.unban_chat_member(chat.id, target_id)
            await client.db.remove_ban(chat.id, target_id)
            await client.activity_logger.log(
                action="UNBAN", chat_id=chat.id, chat_title=chat.title,
                user_id=user.id, user_name=user.first_name,
                target_id=target_id, level="ADMIN"
            )
            await message.reply_text(success(f"{target_mention} has been unbanned."))
        except Exception:
            await message.reply_text(error("Failed to unban. Is the user actually banned?"))

    # ─── /kick ────────────────────────────────────────────────────────────────
    @app.on_message(filters.command("kick") & filters.group)
    async def kick_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        target_id, target_mention, reason = await extract_user_and_reason(client, message)
        if not target_id:
            return await message.reply_text(info("Usage: `/kick @user [reason]` or reply."))

        if target_id == Config.OWNER_ID:
            return await message.reply_text(error("Can't kick the bot owner! 👑"))

        reason = reason or "No reason provided"
        try:
            await client.ban_chat_member(chat.id, target_id)
            await client.unban_chat_member(chat.id, target_id)
            await client.activity_logger.log(
                action="KICK", chat_id=chat.id, chat_title=chat.title,
                user_id=user.id, user_name=user.first_name,
                target_id=target_id, details=f"Reason: {reason}", level="KICK"
            )
            await message.reply_text(
                f"👢 **Kicked!**\n\n"
                f"👤 User: {target_mention}\n"
                f"📝 Reason: {reason}\n"
                f"🛡️ By: {get_user_link(user)}"
            )
        except (ChatAdminRequired, UserAdminInvalid):
            await message.reply_text(error("I don't have permission to kick that user."))

    # ─── /mute ────────────────────────────────────────────────────────────────
    @app.on_message(filters.command("mute") & filters.group)
    async def mute_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        target_id, target_mention, reason = await extract_user_and_reason(client, message)
        if not target_id:
            return await message.reply_text(info("Usage: `/mute @user [reason]` or reply."))

        reason = reason or "No reason provided"
        try:
            await client.restrict_chat_member(chat.id, target_id, ALL_PERMS_OFF)
            await client.activity_logger.log(
                action="MUTE", chat_id=chat.id, chat_title=chat.title,
                user_id=user.id, user_name=user.first_name,
                target_id=target_id, details=f"Reason: {reason}", level="ADMIN"
            )
            await message.reply_text(
                f"🔇 **Muted!**\n\n"
                f"👤 User: {target_mention}\n"
                f"📝 Reason: {reason}\n"
                f"🛡️ By: {get_user_link(user)}"
            )
        except (ChatAdminRequired, UserAdminInvalid):
            await message.reply_text(error("I don't have permission to mute that user."))

    # ─── /unmute ──────────────────────────────────────────────────────────────
    @app.on_message(filters.command("unmute") & filters.group)
    async def unmute_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        target_id, target_mention, _ = await extract_user_and_reason(client, message)
        if not target_id:
            return await message.reply_text(info("Usage: `/unmute @user` or reply."))

        try:
            await client.restrict_chat_member(chat.id, target_id, ALL_PERMS_ON)
            await client.activity_logger.log(
                action="UNMUTE", chat_id=chat.id, chat_title=chat.title,
                user_id=user.id, user_name=user.first_name, target_id=target_id, level="ADMIN"
            )
            await message.reply_text(success(f"{target_mention} has been unmuted."))
        except (ChatAdminRequired, UserAdminInvalid):
            await message.reply_text(error("Failed to unmute."))

    # ─── /warn ────────────────────────────────────────────────────────────────
    @app.on_message(filters.command("warn") & filters.group)
    async def warn_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        target_id, target_mention, reason = await extract_user_and_reason(client, message)
        if not target_id:
            return await message.reply_text(info("Usage: `/warn @user [reason]` or reply."))

        reason = reason or "No reason provided"
        group = await client.db.get_group(chat.id)
        warn_limit = group.get("warn_limit", 3) if group else 3

        warn_count = await client.db.add_warning(chat.id, target_id, reason, user.id)
        await client.activity_logger.log(
            action="WARN", chat_id=chat.id, chat_title=chat.title,
            user_id=user.id, user_name=user.first_name,
            target_id=target_id, details=f"Reason: {reason} | Count: {warn_count}/{warn_limit}", level="WARN"
        )

        if warn_count >= warn_limit:
            try:
                await client.ban_chat_member(chat.id, target_id)
                await client.unban_chat_member(chat.id, target_id)
                await client.db.clear_warnings(chat.id, target_id)
                await message.reply_text(
                    f"⚠️➡️👢 **Auto-Kicked!**\n\n"
                    f"👤 {target_mention} reached **{warn_count}/{warn_limit}** warnings\n"
                    f"📝 Last: {reason}\n"
                    f"Warnings cleared."
                )
            except Exception:
                await message.reply_text(
                    f"⚠️ **Warning {warn_count}/{warn_limit}** — {target_mention}\n"
                    f"📝 {reason}\n_(Couldn't auto-kick — check my permissions)_"
                )
        else:
            await message.reply_text(
                f"⚠️ **Warning {warn_count}/{warn_limit}**\n\n"
                f"👤 User: {target_mention}\n"
                f"📝 Reason: {reason}\n"
                f"{'⚠️ One more warning = kick!' if warn_count == warn_limit - 1 else ''}"
            )

    # ─── /warnings ────────────────────────────────────────────────────────────
    @app.on_message(filters.command("warnings") & filters.group)
    async def warnings_cmd(client: Client, message: Message):
        chat = message.chat
        target_id, target_mention, _ = await extract_user_and_reason(client, message)
        if not target_id:
            return await message.reply_text(info("Usage: `/warnings @user` or reply."))

        warns = await client.db.get_warnings(chat.id, target_id)
        if not warns:
            return await message.reply_text(info(f"{target_mention} has no warnings."))

        group = await client.db.get_group(chat.id)
        warn_limit = group.get("warn_limit", 3) if group else 3

        lines = [f"⚠️ **Warnings for {target_mention}** ({len(warns)}/{warn_limit})"]
        for i, w in enumerate(warns, 1):
            ts = w["timestamp"].strftime("%m/%d %H:%M")
            lines.append(f"`{i}.` {w.get('reason', 'No reason')} — `{ts}`")
        await message.reply_text("\n".join(lines))

    # ─── /clearwarns ──────────────────────────────────────────────────────────
    @app.on_message(filters.command("clearwarns") & filters.group)
    async def clearwarns_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        target_id, target_mention, _ = await extract_user_and_reason(client, message)
        if not target_id:
            return await message.reply_text(info("Usage: `/clearwarns @user` or reply."))

        await client.db.clear_warnings(chat.id, target_id)
        await client.activity_logger.log(
            action="WARNINGS CLEARED", chat_id=chat.id, chat_title=chat.title,
            user_id=user.id, user_name=user.first_name, target_id=target_id, level="ADMIN"
        )
        await message.reply_text(success(f"All warnings cleared for {target_mention}."))

    # ─── /purge [n] ───────────────────────────────────────────────────────────
    @app.on_message(filters.command("purge") & filters.group)
    async def purge_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        args = message.text.split()
        if message.reply_to_message:
            # Delete from replied message to current
            from_id = message.reply_to_message.id
            to_id = message.id
            ids = list(range(from_id, to_id + 1))
        elif len(args) > 1 and args[1].isdigit():
            n = min(int(args[1]), 100)
            ids = list(range(message.id - n, message.id + 1))
        else:
            return await message.reply_text(info("Usage: `/purge [n]` or reply to start message."))

        deleted = 0
        for i in range(0, len(ids), 100):
            chunk = ids[i:i+100]
            try:
                await client.delete_messages(chat.id, chunk)
                deleted += len(chunk)
            except Exception:
                pass

        await client.activity_logger.log(
            action="PURGE", chat_id=chat.id, chat_title=chat.title,
            user_id=user.id, user_name=user.first_name,
            details=f"Deleted ~{deleted} messages", level="ADMIN"
        )
        notice = await client.send_message(chat.id, success(f"Purged ~{deleted} messages."))
        import asyncio; await asyncio.sleep(3)
        try: await notice.delete()
        except Exception: pass

    # ─── /lock & /unlock ──────────────────────────────────────────────────────
    @app.on_message(filters.command("lock") & filters.group)
    async def lock_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))
        try:
            await client.set_chat_permissions(chat.id, ChatPermissions())
            await client.activity_logger.log(
                action="GROUP LOCKED", chat_id=chat.id, chat_title=chat.title,
                user_id=user.id, user_name=user.first_name, level="ADMIN"
            )
            await message.reply_text("🔒 **Group locked.** Only admins can send messages.")
        except Exception:
            await message.reply_text(error("Couldn't lock group. Check my permissions."))

    @app.on_message(filters.command("unlock") & filters.group)
    async def unlock_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))
        try:
            await client.set_chat_permissions(chat.id, ALL_PERMS_ON)
            await client.activity_logger.log(
                action="GROUP UNLOCKED", chat_id=chat.id, chat_title=chat.title,
                user_id=user.id, user_name=user.first_name, level="ADMIN"
            )
            await message.reply_text("🔓 **Group unlocked.** Everyone can send messages.")
        except Exception:
            await message.reply_text(error("Couldn't unlock group."))

    # ─── /guardstatus ─────────────────────────────────────────────────────────
    @app.on_message(filters.command("guardstatus") & filters.group)
    async def guardstatus_cmd(client: Client, message: Message):
        chat = message.chat
        group = await client.db.get_group(chat.id)
        if not group:
            return await message.reply_text(info("Group not initialized. Add me as admin and retry."))

        def st(val): return "🟢" if val else "🔴"

        await message.reply_text(
            f"🛡️ **Guardian Status — {chat.title}**\n"
            f"{'─' * 32}\n"
            f"{st(group.get('vc_guard'))} VC Guard\n"
            f"{st(group.get('anti_flood'))} Anti-Flood  "
            f"  _(limit: {group.get('flood_join_limit', Config.FLOOD_JOIN_LIMIT)}/10s)_\n"
            f"{st(group.get('anti_spam'))} Anti-Spam  "
            f"  _(limit: {group.get('spam_msg_limit', Config.SPAM_MSG_LIMIT)}/5s)_\n"
            f"{st(group.get('anti_link'))} Anti-Link\n"
            f"{st(group.get('min_age_check'))} New Acc Filter\n"
            f"{'─' * 32}\n"
            f"⚠️ Warn Limit: **{group.get('warn_limit', 3)}**\n"
            f"🎯 Flood Action: **{group.get('flood_action', 'kick').upper()}**\n"
            f"🎯 Spam Action: **{group.get('spam_action', 'warn').upper()}**\n"
            f"👥 VC Limit: **{group.get('vc_limit', 0) or 'Unlimited'}**",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("📖 Help", callback_data="help_page:0"),
            ]])
        )

    # ─── /logs [n] ────────────────────────────────────────────────────────────
    @app.on_message(filters.command("logs") & filters.group)
    async def logs_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        args = message.text.split()
        limit = int(args[1]) if len(args) > 1 and args[1].isdigit() else 10
        limit = min(limit, 25)

        logs = await client.db.get_recent_logs(chat.id, limit)
        if not logs:
            return await message.reply_text(info("No activity logs found for this group."))

        LEVEL_ICONS = {"BAN":"🔨","KICK":"👢","WARN":"⚠️","SPAM":"🗑️",
                       "FLOOD":"🌊","VC":"🎙️","ADMIN":"🛡️","SYSTEM":"⚙️","INFO":"ℹ️"}

        lines = [f"📋 **Activity Log — {chat.title}** (last {len(logs)})"]
        lines.append("─" * 28)
        for log in logs:
            ts = log["timestamp"].strftime("%m/%d %H:%M")
            icon = LEVEL_ICONS.get(log.get("level","INFO"), "📋")
            lines.append(f"`{ts}` {icon} **{log['action']}**")
            if log.get("details"):
                lines.append(f"   ↳ _{log['details']}_")

        await message.reply_text("\n".join(lines))

    # ─── /groupinfo ───────────────────────────────────────────────────────────
    @app.on_message(filters.command("groupinfo") & filters.group)
    async def groupinfo_cmd(client: Client, message: Message):
        chat = message.chat
        count = await client.get_chat_members_count(chat.id)
        group = await client.db.get_group(chat.id)
        added = group.get("added_at").strftime("%Y-%m-%d") if group and group.get("added_at") else "Unknown"

        await message.reply_text(
            f"ℹ️ **Group Info**\n\n"
            f"🏠 Name: **{chat.title}**\n"
            f"🆔 ID: `{chat.id}`\n"
            f"👥 Members: **{count}**\n"
            f"🛡️ Guardian since: `{added}`\n"
            f"🔗 Username: @{chat.username or 'Private'}"
        )

    # ─── /ping ────────────────────────────────────────────────────────────────
    @app.on_message(filters.command("ping"))
    async def ping_cmd(client: Client, message: Message):
        import time
        start = time.time()
        msg = await message.reply_text("🏓 Pinging...")
        end = time.time()
        ms = round((end - start) * 1000, 2)
        await msg.edit_text(f"🏓 **Pong!**\n⚡ Response: `{ms}ms`")

    # ─── /uptime ──────────────────────────────────────────────────────────────
    @app.on_message(filters.command("uptime"))
    async def uptime_cmd(client: Client, message: Message):
        from utils.helpers import uptime_string
        up = uptime_string(client.start_time)
        await message.reply_text(
            f"⏱️ **Bot Uptime**\n\n"
            f"🕐 Online for: **{up}**\n"
            f"🚀 Started: `{client.start_time.strftime('%Y-%m-%d %H:%M:%S UTC')}`"
        )

    # ─── /userinfo ────────────────────────────────────────────────────────────
    @app.on_message(filters.command("userinfo") & filters.group)
    async def userinfo_cmd(client: Client, message: Message):
        chat = message.chat
        if message.reply_to_message and message.reply_to_message.from_user:
            target = message.reply_to_message.from_user
        elif len(message.text.split()) > 1:
            try:
                target = await client.get_users(message.text.split()[1])
            except Exception:
                return await message.reply_text(error("User not found."))
        else:
            target = message.from_user

        name = f"{target.first_name or ''} {target.last_name or ''}".strip()
        warn_count = await client.db.get_warning_count(chat.id, target.id)
        is_banned = await client.db.is_banned(chat.id, target.id)
        is_gbanned = await client.db.is_globally_banned(target.id)
        admin = await is_admin(client, chat.id, target.id)

        await message.reply_text(
            f"👤 **User Info**\n\n"
            f"🔤 Name: **{name}**\n"
            f"🆔 ID: `{target.id}`\n"
            f"👤 Username: @{target.username or 'None'}\n"
            f"🤖 Bot: **{'Yes' if target.is_bot else 'No'}**\n"
            f"🛡️ Admin: **{'Yes' if admin else 'No'}**\n"
            f"⚠️ Warnings: **{warn_count}**\n"
            f"🔨 Banned here: **{'Yes' if is_banned else 'No'}**\n"
            f"🌐 G-Banned: **{'Yes' if is_gbanned else 'No'}**"
        )

    # ─── /stats ───────────────────────────────────────────────────────────────
    @app.on_message(filters.command("stats") & filters.group)
    async def stats_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        total_stats = await client.db.get_stats()
        group_logs = await client.db.get_recent_logs(chat.id, 1000)
        bans_here = sum(1 for l in group_logs if l.get("level") == "BAN")
        kicks_here = sum(1 for l in group_logs if l.get("level") == "KICK")
        floods_here = sum(1 for l in group_logs if l.get("level") == "FLOOD")

        await message.reply_text(
            f"📊 **Guardian Stats**\n\n"
            f"**This Group:**\n"
            f"🔨 Bans: **{bans_here}**\n"
            f"👢 Kicks: **{kicks_here}**\n"
            f"🌊 Flood Events: **{floods_here}**\n\n"
            f"**Bot-wide:**\n"
            f"🏠 Groups: **{total_stats['groups']}**\n"
            f"👥 Users: **{total_stats['users']}**\n"
            f"🔨 Total Bans: **{total_stats['total_bans']}**\n"
            f"⚠️ Total Warns: **{total_stats['total_warnings']}**"
        )

    # ─── /active ──────────────────────────────────────────────────────────────
    @app.on_message(filters.command("active") & filters.private)
    async def active_cmd(client: Client, message: Message):
        if not await is_owner(message.from_user.id):
            return
        stats = await client.db.get_stats()
        groups = await client.db.get_all_groups()
        group_list = "\n".join(
            f"• `{g['chat_id']}` — {g.get('title','Unknown')}"
            for g in groups[:20]
        )
        await message.reply_text(
            f"📊 **Active Overview**\n\n"
            f"🏠 Groups: **{stats['groups']}**\n"
            f"👥 Users: **{stats['users']}**\n\n"
            f"**Groups (first 20):**\n{group_list or 'None'}"
        )
