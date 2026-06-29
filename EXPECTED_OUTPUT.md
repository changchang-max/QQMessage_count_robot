# Expected Output Guide

## When Starting the Bot (python main.py)

### Step 1: Initialization (First 3-5 seconds)

```
==================================================
QQ机器人（心跳监控）启动中...
==================================================
[WebSocketServer] 开始初始化ChatManager...
[AgentPool] 开始导入LangChain...
[AgentPool] [OK] 成功导入 langchain_openai.ChatOpenAI
[AgentPool] LangChain组件初始化成功 [OK]
[WebSocketServer] ChatManager初始化成功 [OK]
```

### Step 2: Server Running (Waiting for connections)

```
启动WebSocket服务器，监听 0.0.0.0:9001
服务器已启动，监听 0.0.0.0:9001
Token: napcat_token_070421
心跳监控已启动，等待连接...
```

### Step 3: Waiting State

The bot now waits for:
1. NapCat to connect to the WebSocket
2. User to send a private message

---

## When User Sends Private Message

### Scenario: User QQ 3338366373 sends "在吗"

### Console Output (Real-time)

```
[_process_message] 收到消息: {'self_id': 3660026915, 'user_id': 3338366373, 'time': 1782701979, 'message_type': 'private', 'sender': {'user_id': 3338366373, 'nickname': '寝る子は育つ'}, 'raw_message': '在吗', 'message': '在吗', 'message_format': 'string', ...}

[_process_message] 消息类型: private

[_process_message] 识别为私聊消息

[_process_message] chat_manager已初始化，准备处理私聊

接收消息: [3338366373] 在吗

[3338366373] 调用大模型中...

[3338366373] 大模型输出结果: 在

私信已回复: [3338366373] 在

[WebSocket] 接收到私聊消息: [3338366373] 在吗

[WebSocket] 私聊回复已发送: [3338366373]
```

### Timeline

| Time | Event | Duration |
|------|-------|----------|
| T+0ms | Receive JSON from WebSocket | instant |
| T+1ms | Parse JSON and detect message type | <1ms |
| T+2ms | Identify as private message | <1ms |
| T+3ms | Initialize ChatManager (if not done) | <1ms |
| T+5ms | Load skill (songong) from cache | <10ms |
| T+15ms | Load user memory (if exists) | <10ms |
| T+25ms | Create/retrieve Agent | <10ms |
| T+30ms | **Send to LLM (Agnes API)** | **1000-2000ms** |
| T+1030ms | **Receive LLM response** | - |
| T+1050ms | Format response | <10ms |
| T+1055ms | Save to file | <5ms |
| T+1060ms | Send back via WebSocket | instant |
| **T+1060ms** | **Total response time** | **~1 second** |

---

## Output Breakdown

### Print Statement 1: Message Reception
```
接收消息: [3338366373] 在吗
```
- **Where**: chat_manager.py, handle_private_message()
- **Meaning**: Message successfully received and validated
- **Format**: `接收消息: [user_qq] message_content`

### Print Statement 2: LLM Call Started
```
[3338366373] 调用大模型中...
```
- **Where**: chat_manager.py, handle_private_message()
- **Meaning**: About to call LangChain + Agnes API
- **Format**: `[user_qq] 调用大模型中...`
- **Expected delay after this**: 1-2 seconds

### Print Statement 3: LLM Response
```
[3338366373] 大模型输出结果: 在
```
- **Where**: chat_manager.py, handle_private_message()
- **Meaning**: LLM returned a response
- **Format**: `[user_qq] 大模型输出结果: bot_reply`
- **Reply examples**: 在, 嗯, 在吗, 你好, 怎么了 (depends on bot personality)

### Print Statement 4: Reply Sent
```
私信已回复: [3338366373] 在
```
- **Where**: chat_manager.py, handle_private_message()
- **Meaning**: Conversation saved and reply queued to send
- **Format**: `私信已回复: [user_qq] bot_reply`

### Additional Output (Optional)
```
[WebSocket] 接收到私聊消息: [3338366373] 在吗
[WebSocket] 私聊回复已发送: [3338366373]
```
- **Where**: websocket_server.py, _handle_private_chat()
- **Meaning**: WebSocket-level confirmations
- **Format**: WebSocket message/reply events

---

## Log File Output

### Location
```
data/logs/2026-06-29.log
```

### Content Example
```
2026-06-29 11:06:18,123 - logger - INFO - 处理私聊消息 [3338366373]: 在吗[:50]
2026-06-29 11:06:18,456 - logger - INFO - 创建新Agent [用户: 3338366373, Skill: songong]
2026-06-29 11:06:19,234 - logger - INFO - Agent创建成功 [3338366373]
2026-06-29 11:06:19,456 - logger - INFO - 已保存对话 [3338366373]
2026-06-29 11:06:19,567 - logger - INFO - 已重置心跳 [3338366373]
2026-06-29 11:06:19,678 - logger - INFO - 回复成功 [3338366373]: 在[:50]
```

---

## File Creation

### Location
```
data/messages/3338366373/2026-06-29.md
```

### Content After 2 Messages
```
[11:06:18] 用户: 在吗
[11:06:18] 机器人: 在

[11:07:35] 用户: 最近怎么样
[11:07:36] 机器人: 还不错
```

---

## Error Scenarios & Output

### Scenario 1: LangChain Import Failed
```
[AgentPool] 开始导入LangChain...
[AgentPool] [ERROR] LangChain导入失败: ModuleNotFoundError: No module named 'langchain_openai'
[AgentPool] 请检查是否安装了LangChain: pip install langchain langchain-openai
[WebSocketServer] ChatManager初始化失败 [ERROR]: ModuleNotFoundError: No module named 'langchain_openai'
Traceback (most recent call last):
  File "...", line ...
    from langchain_openai import ChatOpenAI
ModuleNotFoundError: No module named 'langchain_openai'
```
**Fix**: `pip install -r requirements.txt`

### Scenario 2: Agnes API Key Invalid
```
接收消息: [3338366373] 在吗
[3338366373] 调用大模型中...
[3338366373] [ERROR] 生成回复失败: APIError: Unauthorized - invalid API key
```
**Fix**: Check AGNES_API_KEY in environment.env

### Scenario 3: API Rate Limited
```
接收消息: [3338366373] 在吗
[3338366373] 调用大模型中...
[3338366373] [ERROR] 生成回复失败: RateLimitError: Rate limit exceeded
```
**Fix**: Wait a few minutes or upgrade API plan

### Scenario 4: Skill File Missing
```
[AgentPool] 开始导入LangChain...
[AgentPool] [OK] 成功导入 langchain_openai.ChatOpenAI
[_process_message] 收到消息: [3338366373] 在吗
接收消息: [3338366373] 在吗
[3338366373] 调用大模型中...
[3338366373] [ERROR] 生成回复失败: FileNotFoundError: Skill目录不存在: .../skills/exes/songong
```
**Fix**: Ensure songong skill folder exists at `skills/exes/songong/` with SKILL.md, persona.md, memory.md

---

## Testing Output

### Test 1: Initialization
```bash
$ python test_initialization.py

============================================================
QQ Robot Component Initialization Test
============================================================

[1] Testing EnvConfig...
    [OK] EnvConfig loaded successfully
    - Project Root: d:\Code\Projects\qqrobot\QQMessage_count_robot
    - Skills Dir: d:\Code\Projects\qqrobot\QQMessage_count_robot\skills\exes
    - User Messages Dir: d:\Code\Projects\qqrobot\QQMessage_count_robot\data\messages
    - Agnes API Key: sk-qXEoNh...

[2] Testing Logger...
    [OK] Logger initialized

[3] Testing SkillLoader...
    [OK] SkillLoader loaded 'songong' skill
    - Skill Name: ex-songong
    - Persona length: 2212 chars
    - Memory length: 2419 chars

[4] Testing MemoryManager...
    [OK] MemoryManager initialized
    - Base Dir: d:\Code\Projects\qqrobot\QQMessage_count_robot\data\messages

[5] Testing AgentPool...
[AgentPool] 开始导入LangChain...
[AgentPool] [OK] 成功导入 langchain_openai.ChatOpenAI
[AgentPool] LangChain组件初始化成功 [OK]
    [OK] AgentPool initialized
    - ChatOpenAI available: True

[6] Testing ChatManager...
    [OK] ChatManager initialized

[7] Testing WebSocketServer...
    [OK] WebSocketServer initialized

============================================================
All tests completed!
============================================================
```

### Test 2: Message Flow
```bash
$ python test_message_flow.py

======================================================================
QQ Robot - Message Flow Test
======================================================================

[INIT] Initializing ChatManager...
[OK] ChatManager initialized successfully

[TEST] Simulating private message from user 3338366373
[TEST] Message content: '在吗'

[PROCESS] Calling handle_private_message...

----------------------------------------------------------------------
接收消息: [3338366373] 在吗
[3338366373] 调用大模型中...
[3338366373] 大模型输出结果: 在
私信已回复: [3338366373] 在
----------------------------------------------------------------------

[RESULT] Bot reply: 在

[OK] Message processed successfully!
[OK] Bot generated a reply: '在'
[OK] Conversation saved to: d:\Code\Projects\qqrobot\QQMessage_count_robot\data\messages\3338366373\2026-06-29.md
[OK] File content length: 37 chars

======================================================================
TEST PASSED - All components working correctly!
======================================================================
```

---

## What Each Output Means

| Output | Status | Next Step |
|--------|--------|-----------|
| `[OK] EnvConfig loaded` | ✅ Ready | All config loaded |
| `[OK] SkillLoader loaded` | ✅ Ready | Skill available |
| `[OK] AgentPool initialized` | ✅ Ready | LangChain working |
| `[OK] ChatManager initialized` | ✅ Ready | Ready for messages |
| `[OK] WebSocketServer initialized` | ✅ Ready | Waiting for NapCat |
| `心跳监控已启动` | ✅ Ready | Both systems running |
| `接收消息: [QQ] message` | 📨 Received | Processing... |
| `调用大模型中...` | 🔄 Calling | LLM working... |
| `大模型输出结果: reply` | 🤖 Generated | Saving... |
| `私信已回复: [QQ] reply` | ✅ Sent | Done! |

---

## If You See Nothing After Starting

**Check:**
1. Is WebSocket port 9001 accessible?
   ```bash
   netstat -an | findstr :9001
   ```

2. Is NapCat connected?
   - Look for connection log in NapCat output

3. Are debug logs being written?
   ```bash
   tail -f data/logs/2026-06-29.log
   ```

4. Try sending test message:
   - Open QQ
   - Search for bot's QQ number
   - Send a private message
   - Watch console for output

---

**Key Takeaway**: You should see 4 main print statements for each private message:
1. `接收消息` - Message received
2. `调用大模型中` - Calling LLM
3. `大模型输出结果` - LLM responded
4. `私信已回复` - Reply sent
