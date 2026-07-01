# QQ机器人 - LangChain聊天系统

## 📋 项目概述

这是一个基于 LangChain 和 Agnes LLM 的 QQ 机器人聊天系统，支持：
- 🤖 **AI驱动的私聊回复** - 使用LangChain + Agnes-2.0-flash模型
- 💾 **智能记忆管理** - 每日对话存储和自动提纯
- 💓 **心跳监控** - 监测机器人在线状态，超时告警
- 🔌 **NapCat集成** - 通过WebSocket连接QQ
- 📦 **消息批处理** - 智能合并连续消息，减少API调用，提升对话质量（[详细说明](MESSAGE_BATCHER_GUIDE.md)）

## 📚 文档导航

**快速入门**（第一次使用？从这里开始）
- [🚀 启动方式](#-启动方式) - 3步快速启动
- [⚙️ 配置参数说明](#️-配置参数说明) - 环境变量配置

**系统理解**
- [🏗️ 项目结构](#️-项目结构) - 项目组织方式
- [🔧 核心模块功能说明](#-核心模块功能说明) - 各模块职责和功能
- [💬 使用示例](#-使用示例) - 消息处理流程演示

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
│   ├── env_config.py               # 环境配置管理
│   ├── heartbeat.py                # 心跳监控模块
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
│       └── meta.json                # 元数据
│
├── test_initialization.py           # 组件初始化测试
├── test_message_flow.py            # 端到端消息流测试
│
└── [文档文件]                        # README等文档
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
- 记录最后一次消息时间
- 定时检查是否超时
- 发送告警消息到指定群组
- 发送邮件通知

### 8. 日志系统 (`logger.py`)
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

#### 步骤2：验证安装
```bash
python test_initialization.py
```

**预期结果**: 7/7 tests [OK] ✅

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
心跳监控已启动，等待连接...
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
    ├─ 初始化 HeartbeatMonitor
    └─ 启动定时提纯任务
    ↓
监听 WebSocket 连接 (0.0.0.0:9001)
    ↓
等待 NapCat 连接...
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
# 心跳检测目标群组ID
HEARTBEAT_GROUP_ID=860456819

# 心跳检测目标QQ号（@谁发送告警）
HEARTBEAT_TARGET_QQ=3889676766

# 心跳告警消息内容
HEARTBEAT_SEND_MESSAGE=/几点了
```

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
# 测试所有组件初始化
python test_initialization.py

# 测试端到端消息处理
python test_message_flow.py
```

### 常见问题排查

| 问题 | 排查步骤 |
|------|--------|
| **模块导入错误** | 确认运行了 `pip install -r requirements.txt` |
| **API调用失败** | 检查 `environment.env` 中的 API密钥是否正确 |
| **机器人无响应** | 检查 NapCat 是否连接，查看日志中的错误信息 |
| **文件保存失败** | 确保 `data/messages/` 目录存在且有写权限 |
| **控制台输出乱码** | Windows系统的编码问题，不影响实际功能 |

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

# 运行测试
python test_initialization.py
python test_message_flow.py

# 启动机器人
python main.py

# 停止机器人
Ctrl + C
```

---

## 📄 许可证

内部项目 - 2026

**最后更新**: 2026-06-29  
**状态**: ✅ 正式运行中
