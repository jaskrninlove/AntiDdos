"""
Guardian Bot — Start Handler
Beautiful paginated book-style help menu with inline buttons.
"""

import logging
from pyrogram import Client, filters
from pyrogram.types import (
    Message, CallbackQuery,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from config import Config
from utils.helpers import uptime_string

logger = logging.getLogger("StartHandler")

# ─── Help Pages (Book Style) ──────────────────────────────────────────────────

PAGES = [
    # Page 0 — Welcome
    {
        "title": "🛡️ Guardian Bot",
        "text": (
            "**Welcome to Guardian — Your Group's Protector!**\n\n"
            "I'm a professional Anti-Flood & VC Guard bot built to keep your "
            "singing groups and voice chats safe from spammers, fake accounts, "
            "and join floods.\n\n"
            "**What I protect you from:**\n"
            "🌊 Join floods & mass raids\n"
            "🎙️ VC disruptions & ghost joins\n"
            "🗑️ Spam messages & links\n"
            "👻 Fake/bot accounts\n"
            "⚠️ Repeated rule-breakers\n\n"
            "Use the buttons below to browse all commands ⤳"
        ),
    },
    # Page 1 — VC Guard Commands
    {
        "title": "🎙️ VC Guard Commands",
        "text": (
            "**Voice Chat Protection — Core Commands**\n\n"
            "These commands protect your group voice chats:\n\n"
            "🟢 `/vcguard on` — Enable VC guard\n"
            "🔴 `/vcguard off` — Disable VC guard\n"
            "📊 `/vcstatus` — Show VC guard status\n"
            "🚀 `/startvc` — Log VC session start\n"
            "🛑 `/endvc` — Log VC session end\n"
            "👥 `/vclimit [n]` — Max users in VC (0=off)\n"
            "📋 `/vclogs` — Show VC session history\n\n"
            "**How it works:**\n"
            "When VC Guard is ON, I monitor all joins, "
            "auto-kick suspicious accounts, and alert admins "
            "if a flood is detected. 🛡️"
        ),
    },
    # Page 2 — Anti-Flood & Anti-Spam
    {
        "title": "🌊 Anti-Flood & Anti-Spam",
        "text": (
            "**Flood & Spam Protection Commands**\n\n"
            "🌊 `/antiflood on/off` — Toggle join flood detection\n"
            "🗑️ `/antispam on/off` — Toggle message spam filter\n"
            "⏱️ `/floodlimit [n]` — Joins allowed per 10s window\n"
            "💬 `/spmlimit [n]` — Messages allowed per 5s\n"
            "🎯 `/floodaction [kick/ban/mute]` — What to do on flood\n"
            "🔞 `/minage on/off` — Filter new/fresh accounts\n"
            "🔗 `/antilink on/off` — Block links in chat\n\n"
            "**Auto-Detection:**\n"
            "I automatically detect and act on:\n"
            "• Mass join floods (raid protection)\n"
            "• Repeated messages (spam)\n"
            "• Suspicious new accounts\n"
            "• Links & invite spam"
        ),
    },
    # Page 3 — Admin Commands
    {
        "title": "🛡️ Admin Commands",
        "text": (
            "**Commands for Group Admins**\n\n"
            "👢 `/kick [@user/reply]` — Kick a user\n"
            "🔨 `/ban [@user/reply] [reason]` — Ban a user\n"
            "✅ `/unban [@user/reply]` — Unban a user\n"
            "🔇 `/mute [@user/reply]` — Mute a user\n"
            "🔊 `/unmute [@user/reply]` — Unmute a user\n"
            "⚠️ `/warn [@user/reply] [reason]` — Warn a user\n"
            "📋 `/warnings [@user/reply]` — Check warnings\n"
            "🗑️ `/clearwarns [@user/reply]` — Clear warnings\n"
            "📌 `/purge [n]` — Delete last N messages\n"
            "🔒 `/lock` — Lock group chat\n"
            "🔓 `/unlock` — Unlock group chat\n\n"
            "_All admin actions are logged automatically._"
        ),
    },
    # Page 4 — Info & Stats
    {
        "title": "📊 Info & Stats Commands",
        "text": (
            "**Status & Information Commands**\n\n"
            "📊 `/stats` — Bot & group statistics\n"
            "⚡ `/ping` — Check bot response time\n"
            "⏱️ `/uptime` — Bot online duration\n"
            "👥 `/active` — Active groups & users\n"
            "📋 `/logs [n]` — Recent activity logs\n"
            "ℹ️ `/groupinfo` — Current group info\n"
            "👤 `/userinfo [@user]` — User information\n"
            "🛡️ `/guardstatus` — All protection settings\n\n"
            "**Available to:** All group members\n"
            "_(Some stats are admin-only)_"
        ),
    },
    # Page 5 — Owner Commands
    {
        "title": "👑 Owner Commands",
        "text": (
            "**Bot Owner — Special Commands**\n\n"
            "📢 `/broadcast [message]` — Send to all groups\n"
            "🌐 `/gban [@user] [reason]` — Global ban\n"
            "🌐 `/gunban [@user]` — Global unban\n"
            "📊 `/botstats` — Full bot statistics\n"
            "📋 `/alllogs` — All activity across groups\n"
            "🏠 `/allgroups` — List all groups\n"
            "👥 `/allusers` — Total user count\n"
            "⚙️ `/setlimit [setting] [value]` — Adjust thresholds\n"
            "🔄 `/restart` — Restart the bot\n\n"
            "⚠️ _These commands are restricted to the bot owner only._\n"
            f"👑 Owner: `{Config.OWNER_ID}`"
        ),
    },
    # Page 6 — Tips
    {
        "title": "💡 Tips for Singing GCs",
        "text": (
            "**Pro Tips for Protecting Your Singing Group**\n\n"
            "**Before starting a VC:**\n"
            "1️⃣ `/vcguard on` — Enable VC protection\n"
            "2️⃣ `/startvc` — Log the session start\n"
            "3️⃣ `/antiflood on` — Enable flood guard\n\n"
            "**During the VC:**\n"
            "• I auto-kick suspicious accounts joining\n"
            "• Flood alerts are sent to admins instantly\n"
            "• Use `/kick` or `/ban` for manual action\n\n"
            "**After VC ends:**\n"
            "• `/endvc` — Close the session log\n"
            "• `/vclogs` — Review who joined/was kicked\n\n"
            "**Recommended Settings:**\n"
            "`/antiflood on` · `/antispam on`\n"
            "`/minage on` · `/antilink on`"
        ),
    },
]

TOTAL_PAGES = len(PAGES)


def page_keyboard(page: int) -> InlineKeyboardMarkup:
    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton("⬿ Back", callback_data=f"help_page:{page - 1}"))
    nav_row.append(InlineKeyboardButton(f"📄 {page + 1}/{TOTAL_PAGES}", callback_data="noop"))
    if page < TOTAL_PAGES - 1:
        nav_row.append(InlineKeyboardButton("Next ⤳", callback_data=f"help_page:{page + 1}"))

    bottom_row = [
        InlineKeyboardButton("🥂 Updates 🥂", url=f"https://t.me/{Config.SUPPORT_USERNAME}"),
    ]
    return InlineKeyboardMarkup([nav_row, bottom_row])


def build_page_text(page: int) -> str:
    p = PAGES[page]
    return (
        f"**{p['title']}**\n"
        f"{'─' * 28}\n"
        f"{p['text']}\n\n"
        f"_Page {page + 1} of {TOTAL_PAGES} — Use ⬿ ⤳ to navigate_"
    )


# ─── Start in PM ──────────────────────────────────────────────────────────────

START_TEXT = """
🛡️ **Guardian Bot — Anti-DDoS VC Protector**

Hey! I'm Guardian, your professional group protection bot.

I keep your voice chats, singing groups, and communities safe from:
 <blockquote>
 🌊 Join floods & coordinated raids
 🎙️ VC ghost joins & disruptions
 🗑️ Spammers & link-droppers
 👻 Fake/bot accounts
 ⚠️ Repeat rule-breakers
 </blockquote>
Tap **Help** below to see all my commands, or **Add Me** to your group to get started!
"""


def start_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [

            InlineKeyboardButton("🛡️ Add Me to Your Group 🛡️", url=f"https://t.me/{Config.BOT_USERNAME}?startgroup=true"),
        ],
        [
            InlineKeyboardButton("🦋 Help & Commands 🦋", callback_data="help_page:0"),
        ],
        [
            InlineKeyboardButton("🐳 Owner", url=f"https://t.me/imceobiitxh"),
            InlineKeyboardButton("Support 🕸️", url=f"https://t.me/{Config.SUPPORT_USERNAME}"),
        ],
    ])


def register_start_handlers(app: Client):

    @app.on_message(filters.command("start") & filters.private)
    async def start_pm(client: Client, message: Message):
        db = client.db
        user = message.from_user
        await db.add_user(
            user_id=user.id,
            username=user.username,
            name=f"{user.first_name or ''} {user.last_name or ''}".strip()
        )
        await client.activity_logger.log(
            action="BOT STARTED (PM)",
            user_id=user.id,
            user_name=user.first_name,
            details="User started bot in PM",
            level="SYSTEM"
        )
        try:
            await message.reply_photo(
                photo=Config.START_IMAGE,
                caption=START_TEXT,
                reply_markup=start_keyboard()
            )
        except Exception:
            await message.reply_text(START_TEXT, reply_markup=start_keyboard())

    @app.on_message(filters.command("start") & filters.group)
    async def start_group(client: Client, message: Message):
        await message.reply_text(
            "🛡️ **Guardian is active in this group!**\n"
            "Use /help to see all commands, or /guardstatus to check settings.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("📖 Help", callback_data="help_page:0"),
                InlineKeyboardButton("🛡️ Status", callback_data="guard_status"),
            ]])
        )

    @app.on_message(filters.command("help"))
    async def help_cmd(client: Client, message: Message):
        try:
            await message.reply_photo(
                photo=Config.START_IMAGE,
                caption=build_page_text(0),
                reply_markup=page_keyboard(0)
            )
        except Exception:
            await message.reply_text(
                build_page_text(0),
                reply_markup=page_keyboard(0)
            )

    @app.on_callback_query(filters.regex(r"^help_page:(\d+)$"))
    async def help_page_cb(client: Client, cb: CallbackQuery):
        page = int(cb.matches[0].group(1))
        page = max(0, min(page, TOTAL_PAGES - 1))
        try:
            await cb.message.edit_caption(
                caption=build_page_text(page),
                reply_markup=page_keyboard(page)
            )
        except Exception:
            try:
                await cb.message.edit_text(
                    build_page_text(page),
                    reply_markup=page_keyboard(page)
                )
            except Exception:
                pass
        await cb.answer()

    @app.on_callback_query(filters.regex("^noop$"))
    async def noop_cb(client: Client, cb: CallbackQuery):
        await cb.answer("📄 Page indicator", show_alert=False)

    # ─── Bot added to a group ─────────────────────────────────────────────────
    @app.on_message(filters.new_chat_members)
    async def on_bot_added(client: Client, message: Message):
        me = await client.get_me()
        for member in message.new_chat_members:
            if member.id == me.id:
                chat = message.chat
                added_by = message.from_user
                await client.db.add_group(
                    chat_id=chat.id,
                    title=chat.title,
                    added_by=added_by.id if added_by else 0
                )
                await client.activity_logger.log(
                    action="BOT ADDED TO GROUP",
                    chat_id=chat.id,
                    chat_title=chat.title,
                    user_id=added_by.id if added_by else None,
                    user_name=added_by.first_name if added_by else None,
                    details=f"Group: {chat.title} | ID: {chat.id}",
                    level="SYSTEM"
                )
                try:
                    await client.send_photo(
                        chat_id=chat.id,
                        photo=Config.START_IMAGE,
                        caption=(
                            f"🛡️ **Guardian Bot is now active!**\n\n"
                            f"Hello **{chat.title}**! I'm your new group protector.\n\n"
                            f"**Quick Setup for Singing GCs:**\n"
                            f"1️⃣ Make me an admin with ban/kick rights\n"
                            f"2️⃣ `/vcguard on` — Enable VC protection\n"
                            f"3️⃣ `/antiflood on` — Enable flood guard\n"
                            f"4️⃣ `/antispam on` — Enable spam filter\n\n"
                            f"Use /help to see all commands. Let's keep this group safe! 💪"
                        ),
                        reply_markup=InlineKeyboardMarkup([[
                            InlineKeyboardButton("📖 Help", callback_data="help_page:0"),
                            InlineKeyboardButton("⚙️ Setup", callback_data="help_page:6"),
                        ]])
                    )
                except Exception:
                    await client.send_message(
                        chat_id=chat.id,
                        text=(
                            f"🛡️ **Guardian Bot is now active in {chat.title}!**\n\n"
                            f"Make me admin, then use /vcguard on to get started.\n"
                            f"Type /help for all commands."
                        )
                    )
                break
