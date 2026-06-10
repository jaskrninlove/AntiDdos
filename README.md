# 🛡️ Guardian Bot — Anti-Flood VC Protector

```
╔══════════════════════════════════════════════════════════╗
║          GUARDIAN BOT - Anti-Flood VC Protector          ║
║         Professional Telegram Group Guard System         ║
╚══════════════════════════════════════════════════════════╝
```

A professional Telegram group protection bot built specifically for **singing groups and voice chat communities**. Stops join floods, spam raids, and fake accounts before they can disrupt your VC sessions.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🎙️ VC Guard | Auto-kick suspicious accounts joining voice chats |
| 🌊 Anti-Flood | Detect & alert on mass join floods (raids) |
| 🗑️ Anti-Spam | Rate-limit messages, delete spam & links |
| 👻 Fake Acc Filter | Flag accounts with no photo / suspicious names |
| 🔞 New Acc Filter | Kick accounts newer than N days |
| ⚠️ Warning System | Warn → auto-kick/ban when limit reached |
| 🌐 Global Ban | Ban a user across ALL your groups at once |
| 📋 Full Logger | Every action logged to your log channel |
| 📢 Broadcast | Send announcements to all groups |
| 📊 Stats & Uptime | Live bot stats and group activity |

---

## 📋 All Commands

### 🎙️ VC Guard (Admins)
| Command | Description |
|---|---|
| `/vcguard on\|off` | Enable/disable VC protection |
| `/startvc` | Log VC session start + auto-enable guard |
| `/endvc` | End VC session, show summary |
| `/vcstatus` | Show current VC guard status |
| `/vclimit [n]` | Set max VC users (0 = unlimited) |
| `/vclogs` | Show VC session history |

### 🌊 Anti-Flood & Anti-Spam (Admins)
| Command | Description |
|---|---|
| `/antiflood on\|off` | Toggle join flood detection |
| `/antispam on\|off` | Toggle message spam filter |
| `/antilink on\|off` | Block links in chat |
| `/minage on\|off` | Filter new/fresh accounts |
| `/floodaction kick\|ban\|mute` | Action to take on flood |
| `/floodlimit [n]` | Max joins per 10s before alert |

### 🛡️ Moderation (Admins)
| Command | Description |
|---|---|
| `/ban @user [reason]` | Ban a user |
| `/unban @user` | Unban a user |
| `/kick @user [reason]` | Kick a user |
| `/mute @user [reason]` | Mute a user |
| `/unmute @user` | Unmute a user |
| `/warn @user [reason]` | Warn a user |
| `/warnings @user` | Check user warnings |
| `/clearwarns @user` | Clear all warnings |
| `/purge [n]` | Delete last N messages |
| `/lock` | Lock group (admins only) |
| `/unlock` | Unlock group |

### 📊 Info (All/Admins)
| Command | Description |
|---|---|
| `/guardstatus` | All protection settings |
| `/stats` | Group + bot statistics |
| `/ping` | Bot response time |
| `/uptime` | How long bot has been online |
| `/logs [n]` | Recent activity log |
| `/groupinfo` | Current group info |
| `/userinfo [@user]` | User details & warn count |
| `/help` | Paginated help book |

### 👑 Owner Only
| Command | Description |
|---|---|
| `/broadcast [msg]` | Send message to all groups |
| `/gban @user [reason]` | Global ban across all groups |
| `/gunban @user` | Remove global ban |
| `/botstats` | Full bot statistics |
| `/allgroups` | List all groups |
| `/allusers` | Total user count |
| `/alllogs` | Global activity log |
| `/setlimit [setting] [value]` | Adjust flood/spam thresholds |
| `/active` | Active groups & user overview |
| `/restart` | Restart the bot |

---

## ⚙️ Setup Guide

### Step 1 — Get Credentials

1. Go to [my.telegram.org/apps](https://my.telegram.org/apps) → create an app → copy **API_ID** and **API_HASH**
2. Open [@BotFather](https://t.me/BotFather) → `/newbot` → copy your **BOT_TOKEN**
3. Get your user ID from [@userinfobot](https://t.me/userinfobot) → this is your **OWNER_ID**
4. Create a private channel/group for logs → make bot admin → copy the **LOG_CHANNEL** ID

### Step 2 — Configure

```bash
git clone https://github.com/yourusername/guardian-bot
cd guardian-bot
cp .env.example .env
nano .env   # Fill in all values
```

### Step 3 — Deploy (Docker — Recommended)

```bash
docker-compose up -d
docker-compose logs -f guardian_bot
```

### Step 3 (Alternative) — Run Directly

```bash
pip install -r requirements.txt
python main.py
```

### Step 4 — Add to Group

1. Add the bot to your group
2. **Make it admin** with these permissions:
   - ✅ Delete messages
   - ✅ Ban users
   - ✅ Invite users (to read member list)
   - ✅ Manage voice chats (optional, for VC features)
3. Run the quick setup:
```
/vcguard on
/antiflood on
/antispam on
/minage on
/antilink on
```

---

## 🎤 Quick Setup for Singing GCs

Before every VC session, run:
```
/vcguard on
/startvc
```

After the session:
```
/endvc
```

To see what happened:
```
/vclogs
/logs 20
```

---

## 🛡️ How Protection Works

### Join Flood Detection
When more than `FLOOD_JOIN_LIMIT` (default: 5) accounts join within `JOIN_WINDOW` (default: 10 seconds), Guardian:
1. Sends an immediate alert to the group
2. Logs the flood event to your log channel
3. Takes the configured action (kick/ban/mute) on flagged joiners

### Suspicious Account Detection
When VC Guard is ON, every joining account is checked for:
- No profile photo
- Username matching bot-like patterns (e.g. `ab12345`, `user99999`)
- Matching globally banned users

### Spam Detection
- Message rate limiting per user (default: 8 messages / 5 seconds)
- Auto-delete links if anti-link is ON
- Excessive CAPS filtering
- Warnings accumulate → auto-kick/ban at warn limit

---

## 📋 Logger Events

Every single action is logged to your log channel:

| Icon | Event |
|---|---|
| 🌊 | Join flood detected |
| 🎙️ | VC session started/ended |
| 🔨 | User banned |
| 👢 | User kicked |
| ⚠️ | User warned |
| 🗑️ | Spam/link deleted |
| 🛡️ | Admin action |
| ⚙️ | Bot system events |
| 👑 | Owner commands |

---

## 📁 Project Structure

```
guardian_bot/
├── main.py                  # Entry point
├── config.py                # All settings
├── .env.example             # Environment template
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── database/
│   ├── __init__.py
│   └── mongodb.py           # Full DB layer (groups, users, bans, logs, vc sessions)
├── handlers/
│   ├── __init__.py
│   ├── start.py             # /start, /help, book-style paginated menu
│   ├── vc_guard.py          # /vcguard, /startvc, /endvc, join monitoring
│   ├── antispam.py          # /antispam, /antiflood, /antilink, message checking
│   ├── admin.py             # /ban, /kick, /mute, /warn, /purge, /lock etc.
│   ├── owner.py             # /broadcast, /gban, /botstats, /restart etc.
│   └── logger.py            # ActivityLogger class
└── utils/
    ├── __init__.py
    ├── helpers.py           # Permission checks, text helpers, spam detectors
    └── scheduler.py         # Background tasks (cleanup, health check)
```

---

## 🔧 Environment Variables

| Variable | Description | Default |
|---|---|---|
| `API_ID` | Telegram API ID | Required |
| `API_HASH` | Telegram API Hash | Required |
| `BOT_TOKEN` | Bot Token from BotFather | Required |
| `OWNER_ID` | Your Telegram user ID | Required |
| `MONGO_URI` | MongoDB connection string | `localhost:27017` |
| `LOG_CHANNEL` | Channel ID for activity logs | Required |
| `FLOOD_JOIN_LIMIT` | Max joins before flood alert | `5` |
| `JOIN_WINDOW` | Time window for flood check (sec) | `10` |
| `SPAM_MSG_LIMIT` | Max messages per window | `8` |
| `SPAM_WINDOW` | Message rate window (sec) | `5` |
| `MIN_ACCOUNT_AGE_DAYS` | Min account age filter | `30` |

---

## 📝 Notes

- Requires Python 3.10+
- MongoDB 5.0+ recommended
- Bot must be admin in the group to ban/kick
- TTL indexes in MongoDB auto-clean flood tracking data
- Health check runs every 6 hours, logs summary to your log channel

---

## 📄 License

MIT License — free to use, modify, and deploy.
