# Quick Start Guide - QQ Robot with LangChain Chat

## Prerequisites

- Python 3.9+
- Windows (or compatible system)
- NapCat QQ bot framework already configured

## Installation

### Step 1: Install Python Dependencies

```bash
cd d:\Code\Projects\qqrobot\QQMessage_count_robot
pip install -r requirements.txt
```

**Expected packages to install**:
- websockets (WebSocket server)
- python-dotenv (Environment variable management)
- langchain (LLM orchestration)
- langchain-openai (OpenAI-compatible API wrapper)
- aiohttp (Async HTTP for LLM API calls)

### Step 2: Verify Configuration

Edit `environment.env` and ensure these are set:

```env
# Required for LLM
AGNES_API_KEY=sk-xxx...
AGNES_BASE_URL=https://apihub.agnes-ai.com/v1
AGNES_MODEL=agnes-2.0-flash

# WebSocket
WS_HOST=0.0.0.0
WS_PORT=9001
NAPCAT_TOKEN=napcat_token_070421

# Heartbeat (for monitoring)
HEARTBEAT_GROUP_ID=860456819
HEARTBEAT_TARGET_QQ=3889676766

# Email alerts
QQ_EMAIL_SENDER=xxx@qq.com
QQ_EMAIL_RECEIVER=xxx@qq.com
QQ_EMAIL_AUTH_CODE=xxx

# Chat agent config
AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=500
REFINE_HOUR=4
REFINE_MINUTE=0
```

## Running the Bot

### Option 1: Manual Start (for testing/debugging)

```bash
cd d:\Code\Projects\qqrobot\QQMessage_count_robot
python main.py
```

**Expected Output**:
```
==================================================
QQ机器人（心跳监控）启动中...
==================================================
[WebSocketServer] 开始初始化ChatManager...
[AgentPool] 开始导入LangChain...
[AgentPool] [OK] 成功导入 langchain_openai.ChatOpenAI
[WebSocketServer] ChatManager初始化成功 [OK]
服务器已启动，监听 0.0.0.0:9001
心跳监控已启动，等待连接...
```

### Option 2: Background Start (Windows batch script)

Edit `start.bat`:
```batch
@echo off
cd /d d:\Code\Projects\qqrobot\QQMessage_count_robot
python main.py
pause
```

## Testing

### Test 1: Component Initialization

Verify all modules load correctly:

```bash
python test_initialization.py
```

**Expected**: All 7 tests should show `[OK]`

### Test 2: Message Flow

Test the complete message processing pipeline:

```bash
python test_message_flow.py
```

**Expected**:
- ✅ ChatManager initializes
- ✅ Bot generates reply
- ✅ Conversation saved to file
- ✅ TEST PASSED message

## How It Works

### When You Send a Private Message

1. **Message Reception** (NapCat → WebSocket)
   - Your QQ client sends message to bot
   - NapCat forwards it to WebSocket server
   - `websocket_server.py` receives the JSON payload

2. **Message Processing** (WebSocket → ChatManager)
   ```
   Print: "接收消息: [your_qq] your_message"
   ```

3. **LLM Call** (ChatManager → AgentPool → LangChain → Agnes API)
   ```
   Print: "[your_qq] 调用大模型中..."
   ```

4. **Response Generation** (LangChain with songong skill)
   - Loads songong personality and memories
   - Sends to Agnes LLM API
   - Gets back bot's reply
   ```
   Print: "[your_qq] 大模型输出结果: bot_reply"
   ```

5. **Memory Saving** (MemoryManager)
   - Saves conversation to `data/messages/{your_qq}/2026-06-29.md`
   - Format: `[HH:MM:SS] 用户: message\n[HH:MM:SS] 机器人: reply\n`

6. **Reply Sending** (WebSocket → NapCat → QQ)
   ```
   Print: "私信已回复: [your_qq] bot_reply"
   ```
   - Sends reply back through NapCat
   - You receive the message in QQ

### Message Storage

```
data/messages/
└── 3338366373/              (Your QQ number)
    ├── 2026-06-29.md        (Today's conversation log)
    ├── 2026-06-28.md        (Yesterday)
    ├── 2026-06-27.md        (2 days ago)
    ├── 2026_6_29_refine.md  (Refined memory from past days)
    └── ...
```

Each conversation is stored as:
```markdown
[11:06:18] 用户: 在吗
[11:06:18] 机器人: 在

[11:06:35] 用户: 最近怎么样
[11:06:36] 机器人: 还不错
```

### Daily Refinement (4 AM)

Automatically triggered by the scheduler:
1. Finds all unrefined conversation files from previous days
2. Uses LLM to summarize key memory points
3. Saves to `YYYY_M_D_refine.md` (e.g., `2026_6_28_refine.md`)
4. Deletes original conversation files to save space
5. Next conversation uses refined memories for context

## Monitoring & Debugging

### Check Recent Logs

```bash
# View the latest log file
type data\logs\2026-06-29.log

# Or follow logs in real-time
Get-Content data\logs\2026-06-29.log -Wait
```

### Verify Message Was Saved

```bash
# Check if conversation file exists
dir data\messages\3338366373\

# View conversation
type data\messages\3338366373\2026-06-29.md
```

### Common Issues

**Issue**: "ModuleNotFoundError: No module named 'langchain'"
- **Fix**: Run `pip install -r requirements.txt` again

**Issue**: "ChatManager is None" in logs
- **Fix**: Check `environment.env` for AGNES_API_KEY, AGNES_BASE_URL

**Issue**: Bot not responding
- **Cause**: NapCat not forwarding messages, or WebSocket connection issue
- **Check**: Ensure NapCat is running and WebSocket token matches

**Issue**: Error when calling Agnes API
- **Cause**: API key invalid or rate limit exceeded
- **Fix**: Verify AGNES_API_KEY in environment.env

## File Reference

| File | Purpose |
|------|---------|
| `main.py` | Entry point - starts WebSocket server |
| `function/websocket_server.py` | Receives messages from NapCat |
| `function/chat_manager.py` | Orchestrates message handling |
| `function/agent_pool.py` | Manages LangChain agents per user |
| `function/skill_loader.py` | Loads songong personality |
| `function/memory_manager.py` | Saves/loads conversation history |
| `function/env_config.py` | Loads environment configuration |
| `environment.env` | Configuration file (API keys, settings) |
| `config.py` | Fallback configuration |
| `requirements.txt` | Python package dependencies |

## Architecture Diagram

```
┌─ NapCat QQ Bot ──────────────────────┐
│                                       │
│  Receives: Private message            │
│  Sends: JSON via WebSocket            │
└──────────────┬──────────────────────┘
               │
               ▼
    ┌─ WebSocket Server ────┐
    │ websocket_server.py   │
    │ port: 9001            │
    └──────────┬────────────┘
               │
        Detects private message
               │
               ▼
    ┌─ ChatManager ─────────────┐
    │ chat_manager.py           │
    │ handle_private_message()  │
    └──────────┬────────────────┘
               │
         ┌─────┴─────┐
         ▼           ▼
    ┌─SkillLoader┐ ┌─MemoryManager┐
    │Load: songong│ │Load: user mem │
    └──────┬──────┘ └────────┬──────┘
           │                 │
           └────────┬────────┘
                    ▼
          ┌─ AgentPool ──────────┐
          │ get_agent_response()│
          └──────────┬──────────┘
                     │
              Create LangChain Agent
              with Skill + Memory
                     │
                     ▼
          ┌─ LangChain ──────────┐
          │ ChatOpenAI Model     │
          │ (via langchain_openai)│
          └──────────┬──────────┘
                     │
         Call Agnes API (v1 compatible)
                     │
                     ▼
          ┌─ Agnes LLM API ──────┐
          │ agnes-2.0-flash      │
          │ (responds with text) │
          └──────────┬──────────┘
                     │
                     ▼
          ┌─ Save to File ────────┐
          │ data/messages/...     │
          │ .../2026-06-29.md    │
          └──────────┬──────────┘
                     │
                     ▼
          ┌─ Send Reply ──────────┐
          │ via WebSocket → NapCat│
          │ → Your QQ            │
          └──────────────────────┘
```

## Advanced Topics

### Custom Agent Configuration

Edit `environment.env`:
```env
# Adjust LLM behavior
AGENT_TEMPERATURE=0.7    # 0=deterministic, 1=creative
AGENT_MAX_TOKENS=500     # Max response length

# Adjust refinement schedule
REFINE_HOUR=4            # 4 AM
REFINE_MINUTE=0          # 00 minutes
```

### Add New Skills

1. Create folder: `skills/exes/newskill/`
2. Add files:
   - `SKILL.md` (skill description)
   - `persona.md` (personality)
   - `memory.md` (history)
   - `meta.json` (metadata)
3. Call in code: `chat_manager.handle_private_message(qq, msg, skill_name="newskill")`

### Multi-User Support

The system automatically:
- Creates separate agent per user
- Stores memories per user
- Refines memories per user

No additional configuration needed!

---

**Status**: ✅ Ready to Use
**Last Updated**: 2026-06-29
**Test Result**: All tests passed
