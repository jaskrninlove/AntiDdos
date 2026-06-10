"""
Guardian Bot — MongoDB Database Layer
Full async MongoDB interface for all bot data.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING

from config import Config

logger = logging.getLogger("GuardianDB")


class Database:
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.db = None

        # Collections
        self.groups = None
        self.users = None
        self.warnings = None
        self.ban_list = None
        self.activity_logs = None
        self.vc_sessions = None
        self.flood_tracker = None
        self.admins = None

    async def connect(self):
        self.client = AsyncIOMotorClient(Config.MONGO_URI)
        self.db = self.client[Config.DB_NAME]

        # Init collections
        self.groups       = self.db["groups"]
        self.users        = self.db["users"]
        self.warnings     = self.db["warnings"]
        self.ban_list     = self.db["ban_list"]
        self.activity_logs = self.db["activity_logs"]
        self.vc_sessions  = self.db["vc_sessions"]
        self.flood_tracker = self.db["flood_tracker"]
        self.admins       = self.db["admins"]

        # Create indexes
        await self.groups.create_index("chat_id", unique=True)
        await self.users.create_index("user_id", unique=True)
        await self.warnings.create_index([("chat_id", ASCENDING), ("user_id", ASCENDING)])
        await self.ban_list.create_index([("chat_id", ASCENDING), ("user_id", ASCENDING)])
        await self.activity_logs.create_index([("chat_id", ASCENDING), ("timestamp", DESCENDING)])
        await self.vc_sessions.create_index([("chat_id", ASCENDING), ("started_at", DESCENDING)])
        await self.flood_tracker.create_index("expires_at", expireAfterSeconds=0)  # TTL index

        logger.info("✅ Database indexes created")

    # ─── GROUP MANAGEMENT ──────────────────────────────────────────────────────

    async def add_group(self, chat_id: int, title: str, added_by: int) -> Dict:
        doc = {
            "chat_id": chat_id,
            "title": title,
            "added_by": added_by,
            "added_at": datetime.utcnow(),
            "vc_guard": False,
            "anti_spam": True,
            "anti_flood": True,
            "welcome_lock": False,
            "min_age_check": False,
            "captcha": False,
            "warn_limit": 3,
            "flood_action": "kick",    # kick | ban | mute
            "spam_action": "warn",
            "vc_limit": 0,
            "trusted_admins": [],
            "is_active": True,
        }
        await self.groups.update_one(
            {"chat_id": chat_id},
            {"$setOnInsert": doc},
            upsert=True
        )
        return doc

    async def get_group(self, chat_id: int) -> Optional[Dict]:
        return await self.groups.find_one({"chat_id": chat_id})

    async def update_group(self, chat_id: int, update: Dict):
        await self.groups.update_one({"chat_id": chat_id}, {"$set": update}, upsert=True)

    async def get_all_groups(self) -> List[Dict]:
        return await self.groups.find({"is_active": True}).to_list(None)

    async def get_group_count(self) -> int:
        return await self.groups.count_documents({"is_active": True})

    async def toggle_setting(self, chat_id: int, setting: str) -> bool:
        group = await self.get_group(chat_id)
        current = group.get(setting, False) if group else False
        new_val = not current
        await self.update_group(chat_id, {setting: new_val})
        return new_val

    # ─── USER MANAGEMENT ───────────────────────────────────────────────────────

    async def add_user(self, user_id: int, username: str = None, name: str = None):
        await self.users.update_one(
            {"user_id": user_id},
            {"$setOnInsert": {
                "user_id": user_id,
                "username": username,
                "name": name,
                "joined_at": datetime.utcnow(),
                "is_banned": False,
            }},
            upsert=True
        )

    async def get_user_count(self) -> int:
        return await self.users.count_documents({})

    async def is_globally_banned(self, user_id: int) -> bool:
        doc = await self.users.find_one({"user_id": user_id, "is_banned": True})
        return doc is not None

    async def global_ban(self, user_id: int, reason: str, banned_by: int):
        await self.users.update_one(
            {"user_id": user_id},
            {"$set": {"is_banned": True, "ban_reason": reason, "banned_by": banned_by, "banned_at": datetime.utcnow()}},
            upsert=True
        )

    async def global_unban(self, user_id: int):
        await self.users.update_one(
            {"user_id": user_id},
            {"$set": {"is_banned": False, "ban_reason": None}}
        )

    # ─── WARNINGS ──────────────────────────────────────────────────────────────

    async def add_warning(self, chat_id: int, user_id: int, reason: str, warned_by: int) -> int:
        await self.warnings.insert_one({
            "chat_id": chat_id,
            "user_id": user_id,
            "reason": reason,
            "warned_by": warned_by,
            "timestamp": datetime.utcnow()
        })
        count = await self.warnings.count_documents({"chat_id": chat_id, "user_id": user_id})
        return count

    async def get_warnings(self, chat_id: int, user_id: int) -> List[Dict]:
        return await self.warnings.find({"chat_id": chat_id, "user_id": user_id}).to_list(None)

    async def get_warning_count(self, chat_id: int, user_id: int) -> int:
        return await self.warnings.count_documents({"chat_id": chat_id, "user_id": user_id})

    async def clear_warnings(self, chat_id: int, user_id: int):
        await self.warnings.delete_many({"chat_id": chat_id, "user_id": user_id})

    # ─── BAN LIST ──────────────────────────────────────────────────────────────

    async def add_ban(self, chat_id: int, user_id: int, reason: str, banned_by: int):
        await self.ban_list.update_one(
            {"chat_id": chat_id, "user_id": user_id},
            {"$set": {
                "reason": reason,
                "banned_by": banned_by,
                "banned_at": datetime.utcnow()
            }},
            upsert=True
        )

    async def remove_ban(self, chat_id: int, user_id: int):
        await self.ban_list.delete_one({"chat_id": chat_id, "user_id": user_id})

    async def is_banned(self, chat_id: int, user_id: int) -> bool:
        return await self.ban_list.find_one({"chat_id": chat_id, "user_id": user_id}) is not None

    # ─── ACTIVITY LOGGING ──────────────────────────────────────────────────────

    async def log_activity(self, chat_id: int, action: str, user_id: int = None,
                           target_id: int = None, details: str = None, level: str = "INFO"):
        await self.activity_logs.insert_one({
            "chat_id": chat_id,
            "action": action,
            "user_id": user_id,
            "target_id": target_id,
            "details": details,
            "level": level,
            "timestamp": datetime.utcnow()
        })

    async def get_recent_logs(self, chat_id: int, limit: int = 20) -> List[Dict]:
        return await self.activity_logs.find(
            {"chat_id": chat_id}
        ).sort("timestamp", DESCENDING).limit(limit).to_list(None)

    async def get_all_logs_count(self) -> int:
        return await self.activity_logs.count_documents({})

    # ─── VC SESSIONS ───────────────────────────────────────────────────────────

    async def start_vc_session(self, chat_id: int, started_by: int):
        await self.vc_sessions.insert_one({
            "chat_id": chat_id,
            "started_by": started_by,
            "started_at": datetime.utcnow(),
            "ended_at": None,
            "join_count": 0,
            "kick_count": 0,
            "is_active": True
        })

    async def end_vc_session(self, chat_id: int):
        await self.vc_sessions.update_one(
            {"chat_id": chat_id, "is_active": True},
            {"$set": {"ended_at": datetime.utcnow(), "is_active": False}}
        )

    async def get_active_vc(self, chat_id: int) -> Optional[Dict]:
        return await self.vc_sessions.find_one({"chat_id": chat_id, "is_active": True})

    async def increment_vc_joins(self, chat_id: int):
        await self.vc_sessions.update_one(
            {"chat_id": chat_id, "is_active": True},
            {"$inc": {"join_count": 1}}
        )

    async def increment_vc_kicks(self, chat_id: int):
        await self.vc_sessions.update_one(
            {"chat_id": chat_id, "is_active": True},
            {"$inc": {"kick_count": 1}}
        )

    async def get_vc_session_count(self) -> int:
        return await self.vc_sessions.count_documents({})

    # ─── FLOOD TRACKER (TTL auto-expiry) ───────────────────────────────────────

    async def record_join(self, chat_id: int, user_id: int, window_seconds: int) -> int:
        """Records a join event and returns total joins in window."""
        now = datetime.utcnow()
        expires = now + timedelta(seconds=window_seconds)
        await self.flood_tracker.insert_one({
            "chat_id": chat_id,
            "user_id": user_id,
            "type": "join",
            "timestamp": now,
            "expires_at": expires
        })
        count = await self.flood_tracker.count_documents({
            "chat_id": chat_id,
            "type": "join",
            "timestamp": {"$gte": now - timedelta(seconds=window_seconds)}
        })
        return count

    async def record_message(self, chat_id: int, user_id: int, window_seconds: int) -> int:
        """Records a message and returns count in window."""
        now = datetime.utcnow()
        expires = now + timedelta(seconds=window_seconds)
        await self.flood_tracker.insert_one({
            "chat_id": chat_id,
            "user_id": user_id,
            "type": "msg",
            "timestamp": now,
            "expires_at": expires
        })
        count = await self.flood_tracker.count_documents({
            "chat_id": chat_id,
            "user_id": user_id,
            "type": "msg",
            "timestamp": {"$gte": now - timedelta(seconds=window_seconds)}
        })
        return count

    async def clear_flood_data(self, chat_id: int):
        await self.flood_tracker.delete_many({"chat_id": chat_id})

    # ─── STATS ─────────────────────────────────────────────────────────────────

    async def get_stats(self) -> Dict:
        return {
            "groups": await self.get_group_count(),
            "users": await self.get_user_count(),
            "logs": await self.get_all_logs_count(),
            "vc_sessions": await self.get_vc_session_count(),
            "total_bans": await self.ban_list.count_documents({}),
            "total_warnings": await self.warnings.count_documents({}),
        }
