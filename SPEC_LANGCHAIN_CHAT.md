# Spec: LangChain-Powered Personal Chat Agent System

**Project**: QQ Robot 心跳监控 + LangChain Chat System
**Version**: v1.0
**Date**: 2026-06-29
**Status**: Design Phase

---

## 1. 功能概述

### 1.1 核心目标
构建一个**多用户LangChain聊天系统**，将每个用户的对话记录与AI人设(skill)结合，生成个性化的聊天回复，并自动提纯历史记忆。

### 1.2 核心特性
- ✅ 实时聊天：用户发私聊→立即生成个性化回复
- ✅ 内存管理：每用户独立的对话历史与提纯记忆
- ✅ 定时提纯：每日凌晨4点自动提纯前日记忆
- ✅ 多Agent并行：为每个用户维护独立的LangChain Agent
- ✅ Skill集成：所有用户共享基础skill，但上下文独立
- ✅ 心跳联动：用户回复自动重置心跳计时器

---

## 2. 系统架构

### 2.1 模块划分

```
QQMessage_count_robot/
├── function/
│   ├── websocket_server.py         [现有] WebSocket消息接收
│   ├── heartbeat.py                [现有] 心跳监控
│   ├── logger.py                   [现有] 日志系统
│   ├── env_config.py               [新建] 环境配置管理
│   ├── chat_manager.py             [新建] 聊天业务管理
│   ├── memory_manager.py           [新建] 记忆存储与提纯
│   ├── agent_pool.py               [新建] Agent对象池管理
│   └── skill_loader.py             [新建] Skill文件读取器
│
├── data/
│   └── messages/
│       └── {user_qq}/              动态创建
│           ├── 2026-06-28.md       原始聊天记录
│           ├── 2026_6_28_refine.md 提纯后的记忆
│           └── metadata.json       用户元数据
│
├── config.py                       [修改] 添加LLM配置
├── environment.env                 [修改] 添加LLM密钥
└── main.py                         [现有] 启动脚本
```

### 2.2 数据流图

```
┌─────────────────┐
│  User Message   │ (WebSocket)
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│  websocket_server.py            │
│  接收消息，验证私聊              │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  chat_manager.handle_message()  │
│  1. 验证用户存在性               │
│  2. 触发Agent处理               │
│  3. 存储原始对话                │
└────────┬────────────────────────┘
         │
         ├─────────────────────────────────────┐
         │                                     │
         ▼                                     ▼
┌──────────────────────┐        ┌──────────────────────┐
│ agent_pool.get()     │        │ memory_manager.      │
│ 获取或创建Agent      │        │ load_context()       │
└────────┬─────────────┘        │ 加载用户记忆上下文   │
         │                      └──────────┬───────────┘
         │                                 │
         │  skill: SKILL.md               │
         │  memory_context: 提纯+当天记录 │
         │                                 │
         ▼                                 ▼
    ┌──────────────────────────────────────────┐
    │  LangChain Agent                         │
    │  + Claude Model (agnes-2.0-flash)        │
    │  - System Prompt: skill + 记忆上下文     │
    │  - User Input: 用户消息                  │
    └────────────────┬─────────────────────────┘
                     │
                     ▼
            ┌─────────────────┐
            │  LLM Response   │
            └────────┬────────┘
                     │
                     ▼
        ┌────────────────────────┐
        │ memory_manager.save()  │
        │ 存储聊天记录到当天MD   │
        └────────┬───────────────┘
                 │
                 ▼
        ┌─────────────────────────┐
        │ heartbeat.notify()      │
        │ 重置心跳计时器          │
        └────────┬────────────────┘
                 │
                 ▼
        ┌────────────────────────┐
        │ WebSocket Response      │
        │ 返回给用户             │
        └────────────────────────┘
```

### 2.3 定时任务流程

```
每日凌晨 04:00:00
        │
        ▼
┌───────────────────────────┐
│ memory_manager.refine()   │
│ 执行提纯流程              │
└───────────┬───────────────┘
            │
            ├─ 遍历所有用户数据目录
            │
            ├─ 对每个用户：
            │   ├─ 检查是否存在未提纯的记忆
            │   │  (文件名不包含"_refine"后缀)
            │   │
            │   ├─ 读取全部未提纯记忆
            │   │
            │   ├─ 调用LLM提纯
            │   │  (Prompt: 从记忆中提取关键点)
            │   │
            │   ├─ 生成 YYYY_M_D_refine.md
            │   │
            │   └─ 删除原始记忆文件
            │
            ▼
        完成
```

---

## 3. 核心模块设计

### 3.1 env_config.py - 环境配置管理

**职责**: 从environment.env读取配置，提供统一的配置接口

```python
class EnvConfig:
    # WebSocket & 心跳
    WS_TOKEN: str
    HEARTBEAT_*: 相关配置
    
    # LLM配置
    AGNES_API_KEY: str
    AGNES_BASE_URL: str
    AGNES_MODEL: str = "agnes-2.0-flash"
    
    # 路径配置
    SKILLS_DIR: str
    DATA_DIR: str
    USER_MESSAGES_DIR: str
    
    # 系统配置
    REFINE_HOUR: int = 4  # 提纯时间：凌晨4点
    REFINE_MINUTE: int = 0
    
    @classmethod
    def load(cls) -> "EnvConfig":
        """从environment.env加载配置"""
        ...
```

**依赖**: `python-dotenv`, `pathlib`

---

### 3.2 skill_loader.py - Skill加载器

**职责**: 读取skill文件，提供给LangChain使用

```python
class SkillLoader:
    def __init__(self, skill_dir: str):
        self.skill_dir = skill_dir
        
    def load_skill(self, skill_name: str) -> dict:
        """
        返回格式:
        {
            'name': 'songong',
            'description': '...',
            'persona': <persona.md内容>,
            'memory': <memory.md内容>,
            'full_prompt': <组合后的System Prompt>
        }
        """
        ...
        
    def build_system_prompt(self, persona: str, memory: str, 
                           user_memory_context: str) -> str:
        """
        构建最终的System Prompt:
        1. Skill基础Persona
        2. 与该用户的历史记忆
        3. 提纯后的关键记忆点
        4. 当天已有的对话上下文
        """
        ...
```

---

### 3.3 memory_manager.py - 记忆管理器

**职责**: 管理用户对话记忆的存储、加载、提纯

```python
class MemoryManager:
    def __init__(self, base_dir: str, llm_client):
        self.base_dir = base_dir  # data/messages
        self.llm_client = llm_client  # LLM调用客户端
    
    # ===== 存储与读取 =====
    def save_conversation(self, user_qq: int, timestamp: str, 
                         user_msg: str, bot_msg: str) -> None:
        """
        保存对话到当天MD文件
        
        文件位置: data/messages/{user_qq}/{YYYY-MM-DD}.md
        格式:
        [HH:MM:SS] 用户: {user_msg}
        [HH:MM:SS] 机器人: {bot_msg}
        
        """
        ...
    
    def load_today_context(self, user_qq: int) -> str:
        """
        加载当天已有的对话记录，用于上下文
        返回: 当天的完整对话历史字符串
        """
        ...
    
    def load_refined_memories(self, user_qq: int) -> str:
        """
        加载该用户所有提纯后的记忆
        返回: 所有 *_refine.md 文件的拼接内容
        """
        ...
    
    # ===== 提纯流程 =====
    def get_unrefined_memories(self, user_qq: int) -> List[str]:
        """
        查找该用户所有未提纯的记忆文件
        (不包含 "_refine" 后缀的md文件)
        返回: [file_path, ...]
        """
        ...
    
    async def refine_memories(self, user_qq: int) -> None:
        """
        提纯流程:
        1. 获取未提纯记忆列表
        2. 如果列表为空，跳过
        3. 读取所有未提纯记忆内容
        4. 调用LLM进行提纯(见下面Prompt设计)
        5. 生成 {date}_refine.md 文件
        6. 删除原始记忆文件
        """
        ...
    
    async def refine_all_users(self) -> None:
        """
        遍历所有用户，执行提纯
        """
        ...

# === 提纯Prompt设计 ===
"""
REFINE_PROMPT = '''
你是一个专业的对话记忆提纯助手。

以下是与一个特定用户的完整对话记录，来自多个日期:

{conversation_history}

任务:
1. 从这些对话中提取最多5个关键的"记忆点"
2. 每个记忆点应该是：
   - 用户的重要信息（兴趣、偏好、背景等）
   - 双方之间的重要事件或里程碑
   - 用户的情感状态变化
   - 需要在未来对话中记住的内容

3. 记忆点应该简洁、清晰、可在未来对话中直接使用

请以Markdown格式输出，每个记忆点一行。
'''
"""
```

---

### 3.4 agent_pool.py - Agent对象池

**职责**: 管理LangChain Agent的生命周期，实现Agent的创建与复用

```python
class AgentPool:
    def __init__(self, skill_loader: SkillLoader, 
                 memory_manager: MemoryManager,
                 env_config: EnvConfig):
        self.agents = {}  # {user_qq: Agent}
        self.skill_loader = skill_loader
        self.memory_manager = memory_manager
        self.env_config = env_config
    
    def get_or_create_agent(self, user_qq: int, 
                           skill_name: str = "songong") -> Agent:
        """
        获取或创建Agent
        
        流程:
        1. 检查 self.agents[user_qq] 是否存在
        2. 如不存在，创建新Agent:
           - 加载skill
           - 构建system_prompt (skill + 用户记忆)
           - 初始化LangChain Agent
        3. 返回Agent
        """
        ...
    
    def create_langchain_agent(self, user_qq: int, 
                              system_prompt: str) -> Agent:
        """
        使用LangChain创建Agent
        
        配置:
        - Model: agnes-2.0-flash
        - API Key & Base URL: 从env_config获取
        - System Message: system_prompt
        - Temperature: 0.7 (个性化但相对稳定)
        - Max Tokens: 500
        
        返回: LangChain Agent实例
        """
        ...
    
    def get_agent_response(self, user_qq: int, 
                          user_message: str) -> str:
        """
        同步方法，获取Agent回复
        """
        ...
    
    async def get_agent_response_async(self, user_qq: int,
                                       user_message: str) -> str:
        """
        异步方法，获取Agent回复
        """
        ...
    
    def clear_agent(self, user_qq: int) -> None:
        """
        清除特定用户的Agent(可选，用于内存管理)
        """
        ...
```

---

### 3.5 chat_manager.py - 聊天业务管理

**职责**: 协调各个模块，处理用户消息的完整流程

```python
class ChatManager:
    def __init__(self, env_config: EnvConfig):
        self.env_config = env_config
        self.skill_loader = SkillLoader(env_config.SKILLS_DIR)
        self.memory_manager = MemoryManager(env_config.USER_MESSAGES_DIR,
                                           llm_client=None)  # 后续初始化
        self.agent_pool = AgentPool(self.skill_loader, 
                                   self.memory_manager,
                                   env_config)
        self.logger = get_logger()
    
    async def handle_private_message(self, user_qq: int, 
                                     message: str, 
                                     timestamp: str) -> str:
        """
        处理用户私聊消息的主流程
        
        流程:
        1. 验证消息是否为纯文本 (不存储图片/视频/表情)
        2. 获取或创建Agent
        3. 调用Agent生成回复
        4. 保存对话记录到MD
        5. 重置用户心跳 (调用heartbeat.notify())
        6. 返回回复内容
        
        异常处理:
        - 消息为空/不是文本: 返回None
        - LLM调用失败: 记录日志，返回友好提示
        - 文件保存失败: 记录日志，但仍返回回复
        """
        ...
    
    async def start_refine_scheduler(self) -> None:
        """
        启动定时提纯任务
        
        使用APScheduler或asyncio.sleep实现:
        - 每日凌晨4:00执行refine_all_users()
        - 捕获异常，记录日志，但不中断主程序
        """
        ...
```

---

### 3.6 websocket_server.py - WebSocket集成点 (修改)

**修改内容**: 在接收到私聊消息时调用ChatManager

```python
class WebSocketServer:
    def __init__(self, ...):
        ...
        self.chat_manager = ChatManager(env_config=EnvConfig.load())
    
    async def _process_message(self, websocket, message):
        """
        原有逻辑 + 新增聊天逻辑
        """
        message_data = json.loads(message)
        
        # 原有的心跳通知
        if "user_id" in message_data or "group_id" in message_data:
            self.heartbeat.notify()
        
        # 新增：处理私聊文本消息
        if message_data.get("message_type") == "private":
            user_qq = message_data.get("user_id")
            text_content = extract_text_from_message(message_data)
            
            if text_content:  # 只处理文本消息
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # 调用ChatManager处理消息
                bot_reply = await self.chat_manager.handle_private_message(
                    user_qq, text_content, timestamp
                )
                
                # 发送回复
                if bot_reply:
                    reply = {
                        "action": "send_private_msg",
                        "params": {
                            "user_id": user_qq,
                            "message": bot_reply
                        }
                    }
                    await websocket.send(json.dumps(reply, ensure_ascii=False))
```

---

## 4. 数据存储设计

### 4.1 用户目录结构

```
data/messages/
├── 3889676766/                    用户QQ号为目录名
│   ├── 2026-06-28.md             原始聊天记录
│   ├── 2026-06-29.md             当天记录 (实时写入)
│   ├── 2026_6_28_refine.md       提纯后的记忆 (已提纯)
│   ├── 2026_6_27_refine.md       更早的提纯记忆
│   └── metadata.json              用户元数据 (可选)
│
└── 2774118934/
    ├── 2026-06-28.md
    ├── 2026-06-29.md
    └── ...
```

### 4.2 对话记录格式

**文件名**: `YYYY-MM-DD.md` (例: 2026-06-29.md)

**内容格式**:
```markdown
[14:30:25] 用户: 在吗
[14:30:28] 机器人: 在呢嘿嘿

[14:31:10] 用户: 干嘛呢
[14:31:12] 机器人: 想你啊呜呜呜

```

**规则**:
- 每条对话占两行 (用户 + 机器人)
- 时间格式: `HH:MM:SS`
- 只存储文本消息，图片/视频/表情等跳过
- 使用UTF-8编码

### 4.3 提纯记录格式

**文件名**: `YYYY_M_D_refine.md` (例: 2026_6_28_refine.md)

**内容格式**:
```markdown
# 2026年6月28日 记忆提纯

## 关键记忆点

1. 用户最近在做高三复习，压力比较大
2. 用户对王者荣耀和原神感兴趣，经常约机器人打游戏
3. 用户宿舍没有空调，最近比较热，关心用户生活
4. 用户分享了龙族和火影的故事情节，喜欢二次元
5. 用户最近心情不太好，需要陪伴和关心

---
*提纯时间: 2026-06-29 04:00:00*
```

**规则**:
- 最多保留5个关键记忆点
- 每个记忆点简洁明了，能独立理解
- 为未来对话提供上下文支持

---

## 5. 配置文件修改

### 5.1 environment.env (新增)

```env
# === LLM 配置 (Agnes) ===
AGNES_API_KEY=your_api_key_here
AGNES_BASE_URL=https://api.example.com/v1
AGNES_MODEL=agnes-2.0-flash

# === 聊天系统配置 ===
# 定时提纯时间 (小时)
REFINE_HOUR=4
REFINE_MINUTE=0

# 默认Skill名称
DEFAULT_SKILL_NAME=songong

# Agent池配置
AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=500
```

### 5.2 config.py (修改)

```python
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv("environment.env")

# === 路径配置 ===
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
SKILLS_DIR = PROJECT_ROOT / "skills" / "exes"
USER_MESSAGES_DIR = DATA_DIR / "messages"

# === LLM 配置 ===
AGNES_API_KEY = os.environ.get("AGNES_API_KEY", "")
AGNES_BASE_URL = os.environ.get("AGNES_BASE_URL", "")
AGNES_MODEL = os.environ.get("AGNES_MODEL", "agnes-2.0-flash")
AGENT_TEMPERATURE = float(os.environ.get("AGENT_TEMPERATURE", "0.7"))
AGENT_MAX_TOKENS = int(os.environ.get("AGENT_MAX_TOKENS", "500"))

# === 定时任务配置 ===
REFINE_HOUR = int(os.environ.get("REFINE_HOUR", "4"))
REFINE_MINUTE = int(os.environ.get("REFINE_MINUTE", "0"))

# === 默认配置 ===
DEFAULT_SKILL_NAME = os.environ.get("DEFAULT_SKILL_NAME", "songong")
```

---

## 6. 实现阶段划分

### Phase 1: 基础框架 (优先级: ⭐⭐⭐⭐⭐)
- [ ] env_config.py 完成
- [ ] skill_loader.py 完成
- [ ] 文件目录结构创建

### Phase 2: 记忆管理 (优先级: ⭐⭐⭐⭐)
- [ ] memory_manager.py - 存储与读取功能
- [ ] memory_manager.py - 提纯逻辑 (含LLM调用)

### Phase 3: Agent与聊天 (优先级: ⭐⭐⭐⭐)
- [ ] agent_pool.py 完成
- [ ] chat_manager.py 完成
- [ ] websocket_server.py 集成

### Phase 4: 定时任务 (优先级: ⭐⭐⭐)
- [ ] 定时提纯调度器实现
- [ ] 错误处理与日志

### Phase 5: 测试与优化 (优先级: ⭐⭐)
- [ ] 端到端测试
- [ ] 性能优化
- [ ] 文档完善

---

## 7. 关键技术选型

| 功能 | 技术选项 | 备注 |
|------|---------|------|
| LLM接口 | LangChain + Claude (agnes-2.0-flash) | 通过HTTP调用 |
| 定时任务 | APScheduler 或 asyncio.sleep + asyncio.create_task | 保持异步 |
| 文件操作 | pathlib + aiofiles | 支持异步IO |
| 环境配置 | python-dotenv | 现有 |
| 日志 | 现有logger.py | 复用 |

---

## 8. 异常处理与容错

| 场景 | 处理策略 |
|------|---------|
| LLM API超时 | 记录日志，返回通用回复"嗯嗯" |
| 用户目录不存在 | 自动创建 |
| 提纯失败 | 记录日志，保留原始记忆，下次重试 |
| 消息不是文本 | 跳过，不存储 |
| Agent初始化失败 | 记录日志，返回错误提示 |

---

## 9. 性能考虑

- **Agent复用**: 同一用户的Agent在内存中复用，避免重复初始化
- **异步处理**: 所有I/O操作使用async/await
- **内存管理**: 定期清理长时间未使用的Agent (可选)
- **批量提纯**: 所有用户的提纯在同一个定时任务中批量执行

---

## 10. 安全性

- ✅ API Key存储在environment.env (git忽略)
- ✅ 用户数据隔离 (每个用户独立目录)
- ✅ 输入验证 (检查消息类型)
- ✅ 错误不暴露敏感信息

---

## 11. 扩展性

**未来可扩展方向**:
- 支持多个skill切换
- 支持多个LLM供应商
- 持久化Agent池到数据库
- 用户的记忆总结分析
- 对话内容审核

---

## 审查Checklist

- [ ] 架构设计是否清晰？
- [ ] 模块职责是否明确？
- [ ] 数据流是否完整？
- [ ] 异常处理是否充分？
- [ ] 性能是否可接受？
- [ ] 是否存在安全风险？
