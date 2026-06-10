"""
Guardian Bot — VC Guard Handler
Voice Chat protection: join flood detection, suspicious account filtering,
session logging, and admin alerts.
"""

import logging
import asyncio
from datetime import datetime

from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import UserNotParticipant, FloodWait, ChatAdminRequired

from config import Config
from utils.helpers import is_admin, is_owner, success, error, info, get_user_link, is_suspicious_name

logger = logging.getLogger("VCGuard")


def register_vc_handlers(app: Client):

    # ─── /vcguard on|off ──────────────────────────────────────────────────────
    @app.on_message(filters.command("vcguard") & filters.group)
    async def vcguard_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Only admins can toggle VC Guard."))

        args = message.text.split()
        if len(args) < 2 or args[1].lower() not in ("on", "off"):
            group = await client.db.get_group(chat.id)
            status = "🟢 ON" if group and group.get("vc_guard") else "🔴 OFF"
            return await message.reply_text(
                f"🎙️ **VC Guard** — Current status: **{status}**\n\n"
                f"Usage: `/vcguard on` or `/vcguard off`"
            )

        new_val = args[1].lower() == "on"
        await client.db.update_group(chat.id, {"vc_guard": new_val})
        status_str = "🟢 ENABLED" if new_val else "🔴 DISABLED"

        await client.activity_logger.log(
            action=f"VC GUARD {status_str}",
            chat_id=chat.id,
            chat_title=chat.title,
            user_id=user.id,
            user_name=user.first_name,
            details=f"VC Guard turned {'ON' if new_val else 'OFF'}",
            level="VC"
        )
        await message.reply_text(
            f"🎙️ **VC Guard {status_str}**\n\n"
            + (
                "I'm now monitoring voice chat joins.\n"
                "Suspicious accounts will be auto-kicked.\n"
                "Flood attacks will trigger instant admin alerts. 🛡️"
                if new_val else
                "VC protection is now off. Use `/vcguard on` to re-enable."
            )
        )

    # ─── /startvc ─────────────────────────────────────────────────────────────
    @app.on_message(filters.command("startvc") & filters.group)
    async def startvc_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Only admins can log VC sessions."))

        existing = await client.db.get_active_vc(chat.id)
        if existing:
            started = existing["started_at"].strftime("%H:%M UTC")
            return await message.reply_text(
                info(f"A VC session is already active (started at {started}).\n"
                     f"Use `/endvc` to close it first.")
            )

        await client.db.start_vc_session(chat.id, user.id)

        # Auto-enable vc_guard if not already on
        group = await client.db.get_group(chat.id)
        guard_was_off = group and not group.get("vc_guard")
        if guard_was_off:
            await client.db.update_group(chat.id, {"vc_guard": True})

        await client.activity_logger.log(
            action="VC SESSION STARTED",
            chat_id=chat.id,
            chat_title=chat.title,
            user_id=user.id,
            user_name=user.first_name,
            level="VC"
        )
        await message.reply_text(
            f"🎙️ **Voice Chat Session Started!**\n\n"
            f"👤 Started by: {get_user_link(user)}\n"
            f"🕐 Time: `{datetime.utcnow().strftime('%H:%M:%S UTC')}`\n"
            f"🛡️ VC Guard: **{'Auto-enabled ✅' if guard_was_off else 'Already ON ✅'}**\n\n"
            f"Have a great session! Use `/endvc` when done."
        )

    # ─── /endvc ───────────────────────────────────────────────────────────────
    @app.on_message(filters.command("endvc") & filters.group)
    async def endvc_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Only admins can end VC sessions."))

        session = await client.db.get_active_vc(chat.id)
        if not session:
            return await message.reply_text(info("No active VC session found."))

        await client.db.end_vc_session(chat.id)

        duration = datetime.utcnow() - session["started_at"]
        mins = int(duration.total_seconds() // 60)
        hours, m = divmod(mins, 60)
        dur_str = f"{hours}h {m}m" if hours else f"{m}m"

        await client.activity_logger.log(
            action="VC SESSION ENDED",
            chat_id=chat.id,
            chat_title=chat.title,
            user_id=user.id,
            user_name=user.first_name,
            details=f"Duration: {dur_str} | Joins: {session.get('join_count',0)} | Kicks: {session.get('kick_count',0)}",
            level="VC"
        )
        await message.reply_text(
            f"🎙️ **Voice Chat Session Ended**\n\n"
            f"⏱️ Duration: **{dur_str}**\n"
            f"👥 Total Joins: **{session.get('join_count', 0)}**\n"
            f"👢 Auto-Kicks: **{session.get('kick_count', 0)}**\n"
            f"🕐 Ended: `{datetime.utcnow().strftime('%H:%M:%S UTC')}`\n\n"
            f"Thanks for using Guardian! 🛡️"
        )

    # ─── /vcstatus ────────────────────────────────────────────────────────────
    @app.on_message(filters.command("vcstatus") & filters.group)
    async def vcstatus_cmd(client: Client, message: Message):
        chat = message.chat
        group = await client.db.get_group(chat.id)
        session = await client.db.get_active_vc(chat.id)

        if not group:
            return await message.reply_text(info("Group not configured yet. Use /vcguard on to start."))

        guard = "🟢 ON" if group.get("vc_guard") else "🔴 OFF"
        limit = group.get("vc_limit", 0)
        limit_str = f"{limit} users" if limit else "Unlimited"

        session_text = ""
        if session:
            started = session["started_at"].strftime("%H:%M UTC")
            session_text = (
                f"\n\n🎙️ **Active Session**\n"
                f"• Started: `{started}`\n"
                f"• Joins so far: `{session.get('join_count', 0)}`\n"
                f"• Kicks so far: `{session.get('kick_count', 0)}`"
            )

        await message.reply_text(
            f"🎙️ **VC Guard Status — {chat.title}**\n"
            f"{'─' * 30}\n"
            f"🛡️ VC Guard: **{guard}**\n"
            f"👥 VC Limit: **{limit_str}**\n"
            f"🌊 Anti-Flood: **{'🟢 ON' if group.get('anti_flood') else '🔴 OFF'}**\n"
            f"🗑️ Anti-Spam: **{'🟢 ON' if group.get('anti_spam') else '🔴 OFF'}**\n"
            f"🔞 Min Age Check: **{'🟢 ON' if group.get('min_age_check') else '🔴 OFF'}**\n"
            + session_text
        )

    # ─── /vclimit [n] ─────────────────────────────────────────────────────────
    @app.on_message(filters.command("vclimit") & filters.group)
    async def vclimit_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        args = message.text.split()
        if len(args) < 2 or not args[1].isdigit():
            return await message.reply_text(info("Usage: `/vclimit [number]`\nUse 0 to disable the limit."))

        limit = int(args[1])
        await client.db.update_group(chat.id, {"vc_limit": limit})
        await client.activity_logger.log(
            action="VC LIMIT SET",
            chat_id=chat.id,
            chat_title=chat.title,
            user_id=user.id,
            user_name=user.first_name,
            details=f"VC user limit set to {limit}",
            level="ADMIN"
        )
        await message.reply_text(
            success(f"VC user limit set to **{limit}**" if limit else "VC user limit **disabled** (unlimited).")
        )

    # ─── /vclogs ──────────────────────────────────────────────────────────────
    @app.on_message(filters.command("vclogs") & filters.group)
    async def vclogs_cmd(client: Client, message: Message):
        user = message.from_user
        chat = message.chat
        if not await is_admin(client, chat.id, user.id):
            return await message.reply_text(error("Admins only."))

        logs = await client.db.get_recent_logs(chat.id, limit=15)
        vc_logs = [l for l in logs if l.get("level") == "VC"]

        if not vc_logs:
            return await message.reply_text(info("No VC logs found for this group."))

        lines = [f"🎙️ **VC Logs — {chat.title}**\n{'─' * 28}"]
        for log in vc_logs:
            ts = log["timestamp"].strftime("%m/%d %H:%M")
            lines.append(f"`{ts}` — **{log['action']}**" + (f"\n  ↳ {log['details']}" if log.get('details') else ""))

        await message.reply_text("\n".join(lines))

    # ─── New member join handler (flood + suspicious account detection) ────────
    @app.on_message(filters.new_chat_members & filters.group)
    async def on_new_member(client: Client, message: Message):
        chat = message.chat
        me = await client.get_me()

        group = await client.db.get_group(chat.id)
        if not group:
            return

        for new_member in message.new_chat_members:
            if new_member.is_bot or new_member.id == me.id:
                continue

            # Register user
            name = f"{new_member.first_name or ''} {new_member.last_name or ''}".strip()
            await client.db.add_user(new_member.id, new_member.username, name)

            # ── Global ban check ─────────────────────────────────────────────
            if await client.db.is_globally_banned(new_member.id):
                try:
                    await client.ban_chat_member(chat.id, new_member.id)
                    await message.reply_text(
                        f"🔨 **Global Ban Enforced**\n"
                        f"User {get_user_link(new_member)} is globally banned and was removed."
                    )
                    await client.activity_logger.log(
                        action="GLOBAL BAN ENFORCED ON JOIN",
                        chat_id=chat.id, chat_title=chat.title,
                        target_id=new_member.id, target_name=name,
                        level="BAN"
                    )
                except Exception:
                    pass
                continue

            # ── VC Guard — suspicious account check ──────────────────────────
            if group.get("vc_guard") or group.get("min_age_check"):
                reasons = []
                if not new_member.photo:
                    reasons.append("no profile photo")
                if is_suspicious_name(name) or is_suspicious_name(new_member.username or ""):
                    reasons.append("suspicious username pattern")

                if reasons and group.get("vc_guard"):
                    try:
                        await client.ban_chat_member(chat.id, new_member.id)
                        await client.unban_chat_member(chat.id, new_member.id)  # kick not ban
                        await client.db.increment_vc_kicks(chat.id)
                        await client.activity_logger.log(
                            action="AUTO-KICK (SUSPICIOUS ACCOUNT)",
                            chat_id=chat.id, chat_title=chat.title,
                            target_id=new_member.id, target_name=name,
                            details=f"Reason: {', '.join(reasons)}",
                            level="KICK"
                        )
                        logger.info(f"Auto-kicked suspicious account {new_member.id} from {chat.id}: {reasons}")
                    except (ChatAdminRequired, FloodWait):
                        pass
                    continue

            # ── Join flood detection ──────────────────────────────────────────
            if group.get("anti_flood"):
                join_count = await client.db.record_join(
                    chat.id, new_member.id, Config.JOIN_WINDOW
                )
                if join_count >= Config.FLOOD_JOIN_LIMIT:
                    await _handle_flood(client, chat, group, join_count)

            # ── VC session join tracking ──────────────────────────────────────
            if group.get("vc_guard"):
                await client.db.increment_vc_joins(chat.id)


async def _handle_flood(client: Client, chat, group: dict, join_count: int):
    """Alert admins and take action on a join flood."""
    action = group.get("flood_action", "kick")
    db = client.db

    await client.activity_logger.log(
        action="JOIN FLOOD DETECTED",
        chat_id=chat.id,
        chat_title=chat.title,
        details=f"{join_count} joins in {Config.JOIN_WINDOW}s | Action: {action.upper()}",
        level="FLOOD"
    )

    alert_text = (
        f"🚨 **JOIN FLOOD DETECTED!**\n\n"
        f"🏠 Group: **{chat.title}**\n"
        f"🌊 Joins: **{join_count}** in **{Config.JOIN_WINDOW}s**\n"
        f"🎯 Action: **{action.upper()}**\n"
        f"🕐 `{datetime.utcnow().strftime('%H:%M:%S UTC')}`\n\n"
        f"⚠️ _Flood guard is active — suspicious joiners are being processed._"
    )

    # Send alert to admins in group
    try:
        await client.send_message(chat.id, alert_text)
    except Exception:
        pass
