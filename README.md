# QQ机器人 - LangChain聊天系统

## 📋 项目概述

这是一个基于 LangChain 和 Agnes LLM 的 QQ 机器人聊天系统，支持：
- 🤖 **AI驱动的私聊回复** - 使用LangChain + Agnes-2.0-flash模型
- 💾 **智能记忆管理** - 每日对话存储和自动提纯
- 💓 **心跳监控** - 独立线程监测机器人在线状态，超时告警（[技术细节](HEARTBEAT_FIX_README.md)）
- 🔌 **NapCat集成** - 通过WebSocket连接QQ
- 📦 **消息批处理** - 智能合并连续消息，减少API调用，提升对话质量（[详细说明](MESSAGE_BATCHER_GUIDE.md)）
- 👥 **好友申请自动处理** - 支持黑白名单、自动通过/拒绝
- 🔄 **提示词规则系统** - 动态调整回复风格和长度（[详细文档](docs/PROMPT_RULES_GUIDE.md)）

## 📚 文档导航

**快速入门**（第一次使用？从这里开始）
- [🚀 启动方式](#-启动方式) - 3步快速启动
- [⚙️ 配置参数说明](#️-配置参数说明) - 环境变量配置

**系统理解**
- [🏗️ 项目结构](#️-项目结构) - 项目组织方式
- [🔧 核心模块功能说明](#-核心模块功能说明) - 各模块职责和功能
- [💬 使用示例](#-使用示例) - 消息处理流程演示

**专题文档**
- [📦 消息批处理系统](MESSAGE_BATCHER_GUIDE.md) - 完整使用指南
- [📦 消息批处理快速参考](MESSAGE_BATCHER_QUICK_REF.md) - 配置速查
- [💓 心跳机制技术细节](HEARTBEAT_FIX_README.md) - 独立线程实现说明
- [📝 提示词规则系统](docs/PROMPT_RULES_GUIDE.md) - 完整文档
- [📝 提示词规则快速参考](docs/PROMPT_RULES_QUICK_REFERENCE.md) - 配置速查
- [📝 提示词规则总结](PROMPT_RULES_SUMMARY.md) - 5分钟快速了解

**运维与故障排查**
- [📊 监控和调试](#-监控和调试) - 日志查看、测试运行
- [📈 性能指标](#-性能指标) - 系统资源占用
- [🔐 安全建议](#-安全建议) - 安全最佳实践

**定制开发**
- [📝 开发备注](#-开发备注) - 修改AI性格、添加新Skill、自定义LLM
- [🆘 技术支持](#-技术支持) - 获取帮助的方法

---

## 🏗️ 项目结构

```
QQMessage_count_robot/
│
├── main.py                          # 程序入口点
├── config.py                        # Python配置文件
├── environment.env                  # 环境变量配置（API密钥等）
├── requirements.txt                 # Python依赖包
│
├── function/                        # 核心功能模块
│   ├── websocket_server.py         # WebSocket服务器（接收NapCat消息）
│   ├── chat_manager.py             # 聊天业务管理（消息流程编排）
│   ├── agent_pool.py               # Agent对象池（管理LangChain agents）
│   ├── skill_loader.py             # Skill加载器（加载机器人性格）
│   ├── memory_manager.py           # 记忆管理（保存/加载对话记录）
│   ├── message_batcher.py          # 消息批处理器（合并连续消息）
│   ├── message_streamer.py         # 消息流式输出（模拟打字延迟）
│   ├── prompt_limiter.py           # 提示词层面回复限制
│   ├── prompt_rules_manager.py     # 提示词规则管理器
│   ├── friend_request_handler.py   # 好友申请处理器
│   ├── env_config.py               # 环境配置管理
│   ├── heartbeat.py                # 心跳监控模块（独立线程）
│   ├── logger.py                   # 日志系统
│   ├── email_sender.py             # 邮件告警
│   └── utils.py                    # 工具函数
│
├── data/                            # 数据存储目录
│   ├── messages/                    # 用户对话记录
│   │   └── {user_qq}/
│   │       ├── 2026-06-29.md       # 每日对话日志
│   │       └── 2026_6_29_refine.md # 提纯后的记忆（每日4点生成）
│   ├── logs/                        # 应用日志
│   └── configs/                     # 配置文件
│
├── skills/                          # 机器人性格库
│   └── exes/songong/
│       ├── SKILL.md                 # 性格定义和规则
│       ├── persona.md               # 人物设定
│       ├── memory.md                # 关系记忆
│       ├── prompt_rules.json        # 提示词规则配置
│       └── meta.json                # 元数据
│
├── docs/                            # 详细文档目录
│   ├── INDEX.md                     # 文档索引
│   ├── PROMPT_RULES_GUIDE.md        # 提示词规则详细指南
│   └── PROMPT_RULES_QUICK_REFERENCE.md  # 提示词规则快速参考
│
├── test_message_batcher.py          # 消息批处理测试
├── test_message_streamer.py         # 消息流式输出测试
├── test_heartbeat_quick.py          # 心跳机制快速测试
├── test_heartbeat_threading.py      # 心跳机制完整测试
│
└── [文档文件]                        # 各功能模块文档
    ├── README.md                    # 项目主文档（本文件）
    ├── MESSAGE_BATCHER_GUIDE.md     # 消息批处理完整指南
    ├── MESSAGE_BATCHER_QUICK_REF.md # 消息批处理快速参考
    ├── PROMPT_RULES_SUMMARY.md      # 提示词规则总结
    └── HEARTBEAT_FIX_README.md      # 心跳机制技术文档
```

---

## 🔧 核心模块功能说明

### 1. WebSocket 服务器 (`websocket_server.py`)
**职责**: 连接NapCat，接收和处理QQ消息

**主要功能**:
- 监听指定端口（默认9001）等待NapCat连接
- 验证连接token
- 解析NapCat发送的JSON消息
- 识别私聊消息，调用ChatManager处理
- 将机器人回复发送回NapCat
- 同时运行心跳监控

**关键方法**:
- `handler()` - WebSocket连接处理
- `_process_message()` - 消息处理流程
- `_handle_private_chat()` - 私聊消息处理
- `_extract_text_message()` - 提取纯文本内容

### 2. 聊天业务管理 (`chat_manager.py`)
**职责**: 编排整个消息处理流程

**主要功能**:
- 获取或创建用户的LangChain Agent
- 调用Agent生成回复
- 保存对话记录到文件
- 重置用户心跳
- 启动定时提纯任务（每日4点）

**关键方法**:
- `handle_private_message()` - 处理私聊消息的主流程
- `start_refine_scheduler()` - 启动定时提纯任务
- `_execute_refine()` - 执行提纯操作

### 3. Agent对象池 (`agent_pool.py`)
**职责**: 创建和管理每个用户的LangChain Agent

**主要功能**:
- 初始化LangChain ChatOpenAI客户端
- 为每个用户创建独立的Agent
- 将性格Skill和用户记忆组合成System Prompt
- 缓存Agent以提高性能
- 更新用户记忆上下文

**关键方法**:
- `get_or_create_agent()` - 获取或创建Agent
- `create_langchain_agent()` - 使用LangChain创建Agent
- `get_agent_response()` - 获取Agent的回复
- `update_agent_memory()` - 更新Agent的记忆

### 4. Skill加载器 (`skill_loader.py`)
**职责**: 加载和解析机器人的性格定义

**主要功能**:
- 读取skill文件（SKILL.md、persona.md、memory.md）
- 解析YAML Front Matter获取元信息
- 构建完整的System Prompt
- 缓存skill以提高性能

**关键方法**:
- `load_skill()` - 加载指定skill
- `build_system_prompt()` - 构建System Prompt
- `get_langchain_system_message()` - 获取LangChain格式的消息

### 5. 记忆管理 (`memory_manager.py`)
**职责**: 管理用户的对话记录和记忆提纯

**主要功能**:
- 为每个用户创建独立目录
- 每日对话记录存储为MD文件
- 加载用户的历史记忆作为上下文
- 识别未提纯的记忆文件
- 提纯旧对话为简化的记忆点
- 删除已提纯的原始文件

**关键方法**:
- `save_conversation()` - 保存对话
- `load_today_context()` - 加载今天的对话
- `get_user_memory_context()` - 获取用户记忆上下文
- `refine_all_users()` - 提纯所有用户的记忆

### 6. 环境配置 (`env_config.py`)
**职责**: 管理所有配置参数

**主要功能**:
- 从environment.env加载配置
- 提供统一的配置接口
- 验证必要的配置项
- 创建必要的目录

**关键属性**:
- LLM配置: AGNES_API_KEY, AGNES_BASE_URL, AGNES_MODEL
- Agent配置: AGENT_TEMPERATURE, AGENT_MAX_TOKENS
- WebSocket配置: WS_HOST, WS_PORT, WS_TOKEN
- 路径配置: PROJECT_ROOT, DATA_DIR, SKILLS_DIR, USER_MESSAGES_DIR
- 定时任务: REFINE_HOUR, REFINE_MINUTE

### 7. 心跳监控 (`heartbeat.py`)
**职责**: 监控机器人活跃状态

**主要功能**:
- **独立线程运行**：使用单独的Python线程，不受主事件循环阻塞影响
- 记录最后一次消息时间
- 定时检查是否超时（默认300秒）
- 发送告警消息到指定群组（通过线程安全的方式）
- 发送邮件通知（回复超时120秒后）
- **线程安全**：使用`threading.Lock`保护共享状态

**关键特性**:
- 大模型API调用阻塞时心跳仍能正常工作
- 邮件告警在独立线程中发送，可靠性高
- 1秒精度的计时，不受主线程影响

**详细技术文档**: [HEARTBEAT_FIX_README.md](HEARTBEAT_FIX_README.md)

### 8. 消息批处理 (`message_batcher.py`)
**职责**: 合并用户连续发送的多条消息

**主要功能**:
- 收集用户在短时间内发送的多条消息
- 使用定时器检测用户停止发送
- 合并消息后统一调用大模型
- 为每个用户独立管理批处理队列

**详细文档**: [MESSAGE_BATCHER_GUIDE.md](MESSAGE_BATCHER_GUIDE.md)

### 9. 消息流式输出 (`message_streamer.py`)
**职责**: 模拟自然的打字速度发送回复

**主要功能**:
- 将长回复分句发送
- 根据句子长度计算延迟
- 添加随机波动模拟真实打字

### 10. 提示词规则管理 (`prompt_rules_manager.py`)
**职责**: 动态调整AI回复的风格和长度

**主要功能**:
- 根据配置文件控制回复句数
- 支持特殊时期规则（无限制）
- 词频控制和优化建议

**详细文档**: [docs/PROMPT_RULES_GUIDE.md](docs/PROMPT_RULES_GUIDE.md)

### 11. 好友申请处理 (`friend_request_handler.py`)
**职责**: 自动处理好友申请

**主要功能**:
- 自动通过/拒绝好友申请
- 黑白名单过滤
- 自定义拒绝消息

### 12. 日志系统 (`logger.py`)
**职责**: 记录系统运行日志

**主要功能**:
- 输出到console
- 写入日志文件 (`data/logs/`)
- 按日期轮转日志文件
- 多级别日志记录（DEBUG, INFO, WARNING, ERROR）

---

## 🚀 启动方式

### 快速启动（3步）

#### 步骤1：安装依赖
```bash
cd QQMessage_count_robot
pip install -r requirements.txt
```

**预期输出**:
```
Successfully installed langchain-1.3.11 langchain-openai-1.3.3 aiohttp-3.14.1 ...
```

#### 步骤2：配置环境变量
复制 `environment.env.example` 为 `environment.env` 并填写配置：
```bash
cp environment.env.example environment.env
```

编辑 `environment.env` 文件，至少配置：
- `AGNES_API_KEY` - Agnes API密钥
- `NAPCAT_TOKEN` - NapCat连接token
- 其他配置项（可选）

#### 步骤3：启动机器人
```bash
python main.py
```

**预期输出**:
```
==================================================
QQ机器人（心跳监控）启动中...
==================================================
[WebSocketServer] 开始初始化ChatManager...
[AgentPool] 开始导入LangChain...
[AgentPool] [OK] 成功导入 langchain_openai.ChatOpenAI
[WebSocketServer] ChatManager初始化成功 [OK]
启动WebSocket服务器，监听 0.0.0.0:9001
服务器已启动，监听 0.0.0.0:9001
Token: napcat_token_070421
心跳监控已启动 (独立线程) [interval=300s, reply_timeout=120s]
等待连接...
```

### 程序运行流程

```
启动 main.py
    ↓
创建 WebSocketServer
    ├─ 初始化 ChatManager
    │  ├─ 加载 EnvConfig
    │  ├─ 初始化 SkillLoader
    │  ├─ 初始化 MemoryManager
    │  └─ 初始化 AgentPool
    ├─ 初始化 MessageBatcher
    ├─ 初始化 MessageStreamer
    ├─ 初始化 FriendRequestHandler
    ├─ 初始化 HeartbeatMonitor（独立线程）
    └─ 启动定时提纯任务
    ↓
监听 WebSocket 连接 (0.0.0.0:9001)
    ↓
等待 NapCat 连接...
```

### 测试验证

运行测试脚本验证功能：

```bash
# 测试消息批处理
python test_message_batcher.py

# 测试消息流式输出
python test_message_streamer.py

# 测试心跳机制（快速）
python test_heartbeat_quick.py

# 测试心跳机制（完整，含阻塞测试）
python test_heartbeat_threading.py
```

---

## ⚙️ 配置参数说明

### environment.env 配置文件

#### LLM API 配置
```env
# Agnes API密钥（从https://agnes-ai.com获取）
AGNES_API_KEY="sk-替换成你自己的api秘钥"

# Agnes API基础URL
AGNES_BASE_URL=https://apihub.agnes-ai.com/v1

# 使用的LLM模型
AGNES_MODEL=agnes-2.0-flash
```
>注：可以到[官网](https://agnes-ai.com/)免费申请一个apikey

#### 聊天Agent配置
```env
# 模型温度（0-1，0=精确/有序，1=创意/随机）
AGENT_TEMPERATURE=0.7

# 单次回复最大token数（限制回复长度）
AGENT_MAX_TOKENS=500
```

#### 定时提纯配置
```env
# 每日提纯时间（小时，0-23）
REFINE_HOUR=4

# 每日提纯时间（分钟，0-59）
REFINE_MINUTE=0
```

#### WebSocket 配置
```env
# WebSocket服务器监听地址
WS_HOST=0.0.0.0

# WebSocket服务器端口
WS_PORT=9001

# NapCat连接token（需与NapCat配置一致）
NAPCAT_TOKEN=napcat_token_070421
```

#### 心跳监控配置
```env
# 心跳间隔（秒）- 多久未收到消息时触发告警
HEARTBEAT_INTERVAL=300

# 回复超时（秒）- 发送告警后多久未收到回复时发送邮件
HEARTBEAT_REPLY_TIMEOUT=120

# 心跳检测目标群组ID
HEARTBEAT_GROUP_ID=860456819

# 心跳检测目标QQ号（@谁发送告警）
HEARTBEAT_TARGET_QQ=3889676766

# 心跳告警消息内容
HEARTBEAT_SEND_MESSAGE=心跳告警: 机器人超过5分钟未收到消息，请回复以确认正常运行。
```

**心跳机制说明**:
- 心跳监控运行在独立线程中，不受大模型调用阻塞影响
- 当超过`HEARTBEAT_INTERVAL`秒未收到消息时，发送告警到指定群组
- 如果告警后`HEARTBEAT_REPLY_TIMEOUT`秒内未收到目标用户回复，发送邮件通知
- 详细技术文档：[HEARTBEAT_FIX_README.md](HEARTBEAT_FIX_README.md)

#### 邮件告警配置
```env
# 发送方邮箱（QQ邮箱）
QQ_EMAIL_SENDER=换成自己的发送方邮箱

# 接收方邮箱
QQ_EMAIL_RECEIVER=接收掉线消息的邮箱

# QQ邮箱授权码（从QQ邮箱设置获取）
QQ_EMAIL_AUTH_CODE=换成自己的邮箱授权码
```

#### 机器人身份配置
```env
# 默认使用的skill名称
DEFAULT_SKILL_NAME=songong
```

#### 消息批处理配置
```env
# 消息批处理等待时间（秒）- 用户停止发送消息后等待多久才调用大模型
MESSAGE_BATCH_WAIT_TIME=3.0
```
详细说明：[MESSAGE_BATCHER_GUIDE.md](MESSAGE_BATCHER_GUIDE.md)

#### 消息流式输出配置
```env
# 每个字符的平均打字时间（秒）
MESSAGE_TIME_PER_CHAR=0.1

# 每条消息的最小延迟时间（秒）
MESSAGE_MIN_DELAY=0.5

# 每条消息的最大延迟时间（秒）
MESSAGE_MAX_DELAY=5.0

# 随机波动范围（秒）
MESSAGE_RANDOM_RANGE=0.3
```

#### 提示词规则配置
```env
# 回复模式: normal（1-3句）/ relaxed（1-5句）/ strict（1句）
RESPONSE_MODE=normal

# 是否启用动态模式调整（根据时间自动切换）
ENABLE_DYNAMIC_MODE=false

# 动态模式配置 - 工作时间模式（9-17点）
WORK_HOURS_MODE=strict

# 动态模式配置 - 休闲时间模式（18-23点）
CASUAL_HOURS_MODE=normal

# 动态模式配置 - 晚夜时间模式（0-8点）
NIGHT_HOURS_MODE=relaxed
```
详细说明：[PROMPT_RULES_SUMMARY.md](PROMPT_RULES_SUMMARY.md)

#### 好友申请配置
```env
# 是否自动通过好友申请
AUTO_ACCEPT_FRIEND=true

# 好友申请黑名单（QQ号，逗号分隔）
FRIEND_BLACKLIST=

# 好友申请白名单（QQ号，逗号分隔，为空表示不限制）
FRIEND_WHITELIST=

# 拒绝好友申请时的回复消息（为空则不回复）
FRIEND_REJECT_MESSAGE=
```

### config.py 中的配置

大多数配置已从environment.env读取，但也可直接在config.py中修改：

```python
# WebSocket配置
WS_HOST = "0.0.0.0"           # 监听地址
WS_PORT = 9001                 # 监听端口
WS_TOKEN = "napcat_token_..."  # 连接token

# 心跳配置
HEARTBEAT_INTERVAL = 300       # 心跳间隔（秒）
HEARTBEAT_REPLY_TIMEOUT = 120  # 回复超时（秒）

# LLM配置
AGNES_API_KEY = "sk-..."       # API密钥
AGNES_BASE_URL = "https://..." # API基础URL
AGNES_MODEL = "agnes-2.0-flash" # 模型名称

# Agent配置
AGENT_TEMPERATURE = 0.7        # 模型温度
AGENT_MAX_TOKENS = 500         # 最大token数
```

---

## 💬 使用示例

### 1. 用户发送私聊

用户QQ `1234567890` 发送消息："在吗"

### 2. 系统处理流程

```
WebSocket接收消息
    ↓
[PRINT] 接收消息: [1234567890] 在吗
    ↓
获取/创建用户Agent
    ↓
[PRINT] [1234567890] 调用大模型中...
    ↓
LangChain调用Agnes API
    ↓
[PRINT] [1234567890] 大模型输出结果: 在
    ↓
保存对话: data/messages/1234567890/2026-06-29.md
    ↓
重置心跳
    ↓
[PRINT] 私信已回复: [1234567890] 在
    ↓
通过WebSocket发送回复给用户
```

### 3. 对话文件格式

**文件**: `data/messages/1234567890/2026-06-29.md`

```markdown
[11:06:18] 用户: 在吗
[11:06:18] 机器人: 在

[11:07:35] 用户: 最近怎么样
[11:07:36] 机器人: 还不错，就是有点累
```

### 4. 每日提纯

**时间**: 每天 04:00（凌晨4点）

**操作**:
1. 识别昨天及之前的未提纯记忆文件
2. 调用LLM总结关键信息
3. 生成提纯文件: `data/messages/1234567890/2026_6_28_refine.md`
4. 删除原始对话文件

**提纯文件示例**:
```markdown
# 用户记忆 - 2026-06-28

## 关键点
- 用户习惯在上午主动找机器人聊天
- 对动漫和游戏感兴趣
- 偏好简短、快速的回复
- 午间时段活跃度较低

## 交互风格
- 开场通常用"在吗"或"人呢"
- 对机智、幽默的回复反应良好
- 不喜欢过长的文字

## 重要事项
- 最近提到没有空调，容易感到热
```

---

## 📊 监控和调试

### 查看实时日志
```bash
tail -f data/logs/2026-06-29.log
```

### 查看保存的对话
```bash
# 列出某用户的所有对话文件
dir data\messages\1234567890\

# 查看今天的对话
type data\messages\1234567890\2026-06-29.md
```

### 运行测试

```bash
# 测试消息批处理
python test_message_batcher.py

# 测试消息流式输出
python test_message_streamer.py

# 测试心跳机制（快速）
python test_heartbeat_quick.py

# 测试心跳机制（完整，含阻塞测试）
python test_heartbeat_threading.py
```

### 常见问题排查

| 问题 | 排查步骤 |
|------|--------|
| **模块导入错误** | 确认运行了 `pip install -r requirements.txt` |
| **API调用失败** | 检查 `environment.env` 中的 API密钥是否正确 |
| **机器人无响应** | 检查 NapCat 是否连接，查看日志中的错误信息 |
| **文件保存失败** | 确保 `data/messages/` 目录存在且有写权限 |
| **控制台输出乱码** | Windows系统的编码问题，不影响实际功能 |
| **心跳邮件未发送** | 检查邮箱配置、QQ邮箱授权码，查看 [HEARTBEAT_FIX_README.md](HEARTBEAT_FIX_README.md) |
| **消息未合并** | 检查 MESSAGE_BATCH_WAIT_TIME 配置，查看 [MESSAGE_BATCHER_GUIDE.md](MESSAGE_BATCHER_GUIDE.md) |

---

## 📈 性能指标

| 指标 | 数值 |
|------|------|
| 响应延迟 | ~1-2 秒（包括API调用） |
| 内存占用 | ~150 MB（基础） |
| 单日单用户存储 | ~1 KB |
| 支持并发用户 | 无限制（异步架构） |
| 启动时间 | ~3 秒 |

---

## 🔐 安全建议

1. **API密钥保护**
   - 不要将API密钥提交到Git仓库
   - 使用environment.env管理敏感信息
   - 定期轮换API密钥

2. **邮件配置**
   - 使用QQ邮箱授权码而非真实密码
   - 授权码可以随时撤销

3. **日志管理**
   - 定期清理旧日志文件
   - 不在日志中记录用户隐私信息

---

## 📝 开发备注

### 修改AI性格

编辑 `skills/exes/songong/` 下的文件：
- `persona.md` - 修改性格特征
- `memory.md` - 修改关系背景
- `SKILL.md` - 修改行为规则

**修改后需要清除缓存**，然后重新启动机器人才能生效：

```bash
# 清除所有缓存（推荐）
python clear_cache.py all

# 或只清除特定skill的缓存
python clear_cache.py skill songong

# 然后重启机器人
python main.py
```

#### 缓存清除说明

修改skill文件后必须清除缓存的原因：
- SkillLoader会缓存已加载的skill，避免重复读取文件
- AgentPool会缓存每个用户的Agent实例，包含旧的system_prompt
- 不清除缓存的话，修改的skill规则不会生效

**缓存清除工具** (`clear_cache.py`)
- `python clear_cache.py all` - 清除所有缓存
- `python clear_cache.py skill <name>` - 清除特定skill缓存
- `python clear_cache.py user <qq>` - 清除特定用户的Agent缓存

### 添加新的Skill

1. 在 `skills/exes/` 创建新目录
2. 添加 `SKILL.md`, `persona.md`, `memory.md` 文件
3. 在代码中调用时指定skill名称

### 自定义LLM模型

如要使用其他兼容OpenAI的LLM：
1. 修改 `environment.env` 中的 `AGNES_BASE_URL`
2. 修改 `AGNES_MODEL` 为新模型名称
3. 确保API密钥仍然有效

---

## 🆘 技术支持

### 如何获取帮助

1. **查看日志**: 检查 `data/logs/` 下的日志文件
2. **运行测试**: 执行 `python test_initialization.py` 和 `python test_message_flow.py`
3. **查阅代码注释**: 各模块都有详细的中文注释

### 常见命令

```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp environment.env.example environment.env
# 然后编辑 environment.env 填写配置

# 运行测试
python test_message_batcher.py
python test_heartbeat_quick.py

# 启动机器人
python main.py

# 停止机器人
Ctrl + C
```

---

## 📚 相关文档

### 核心功能文档
- [消息批处理完整指南](MESSAGE_BATCHER_GUIDE.md)
- [消息批处理快速参考](MESSAGE_BATCHER_QUICK_REF.md)
- [心跳机制技术文档](HEARTBEAT_FIX_README.md)

### 提示词规则系统
- [提示词规则详细指南](docs/PROMPT_RULES_GUIDE.md)
- [提示词规则快速参考](docs/PROMPT_RULES_QUICK_REFERENCE.md)
- [提示词规则总结](PROMPT_RULES_SUMMARY.md)

### 文档索引
- [docs 目录索引](docs/INDEX.md)

---

## 📄 许可证

内部项目 - 2026

**最后更新**: 2026-07-02  
**状态**: ✅ 正式运行中  
**最近更新**: 心跳机制独立线程优化，清理过时文档
