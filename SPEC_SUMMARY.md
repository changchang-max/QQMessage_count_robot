# Spec 要点总结

## 📋 系统概览

一个多用户LangChain聊天系统，集成于现有的QQ机器人心跳监控框架中。

### 核心流程
```
用户私聊 → WebSocket接收 → ChatManager处理 
→ Agent(Skill + 用户记忆) → LLM生成回复 
→ 存储对话记录 → 重置心跳 → 发送回复
```

---

## 🏗️ 系统架构

### 新增6个模块

| 模块 | 职责 | 关键函数 |
|------|------|---------|
| **env_config.py** | 环境配置管理 | `EnvConfig.load()` |
| **skill_loader.py** | Skill文件读取 | `load_skill()`, `build_system_prompt()` |
| **memory_manager.py** | 对话记忆存储与提纯 | `save_conversation()`, `refine_memories()` |
| **agent_pool.py** | LangChain Agent对象池 | `get_or_create_agent()` |
| **chat_manager.py** | 业务流程协调 | `handle_private_message()` |
| **websocket_server.py** | 修改：集成ChatManager | 新增聊天处理逻辑 |

---

## 💾 数据存储结构

### 用户目录 (data/messages/{user_qq}/)

```
2026-06-29.md              当天原始对话记录 (实时追写)
2026_6_28_refine.md        6月28日提纯记忆 (已删除原文件)
2026_6_27_refine.md        6月27日提纯记忆
metadata.json              用户元数据 (可选)
```

### 对话记录格式

```
[14:30:25] 用户: 在吗
[14:30:28] 机器人: 在呢嘿嘿

[14:31:10] 用户: 干嘛呢
[14:31:12] 机器人: 想你啊呜呜呜
```

**规则**:
- 只存储**纯文本**消息 (图片/视频/表情不存)
- 时间格式: HH:MM:SS
- UTF-8编码

---

## 🔄 定时提纯流程

**触发**: 每日凌晨 04:00:00

**流程**:
1. 遍历所有用户的data/messages/{user_qq}/
2. 找出所有**未提纯**的记忆 (不含"_refine"后缀的.md)
3. 如果存在未提纯记忆:
   - 读取全部内容
   - 调用LLM提纯 (提取≤5个关键点)
   - 生成 `YYYY_M_D_refine.md` 文件
   - **删除**原始记忆文件
4. 所有提纯后的记忆可用于后续对话上下文

---

## 🤖 Agent与记忆上下文

### System Prompt 构成

```
= 基础Skill (persona + memory从skill文件读取)
+ 该用户的所有提纯记忆 (所有*_refine.md拼接)
+ 当天已有的对话上下文 (当天.md的完整内容)
```

### Agent生命周期

- **创建**: 用户首次私聊时创建
- **复用**: 内存中保存，该用户后续消息复用同一Agent
- **更新**: 每条对话后，Agent的"内存"会自动更新(当天.md追加)

---

## 📝 环境配置新增项

### environment.env

```env
AGNES_API_KEY=your_api_key
AGNES_BASE_URL=https://api.example.com/v1
AGNES_MODEL=agnes-2.0-flash

REFINE_HOUR=4
REFINE_MINUTE=0
DEFAULT_SKILL_NAME=songong

AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=500
```

### config.py

现有配置 + 新增LLM配置变量

---

## ⚡ 关键技术点

| 功能 | 技术 | 说明 |
|------|------|------|
| LLM调用 | LangChain | 通过HTTP调用Claude (agnes-2.0-flash) |
| 定时任务 | APScheduler或asyncio | 每日04:00执行提纯 |
| 异步IO | aiofiles | 异步读写文件 |
| 日志 | 现有logger.py | 复用 |

---

## 🔐 安全与容错

✅ **API Key**: 存在environment.env (git忽略)
✅ **用户隔离**: 每用户独立目录
✅ **输入验证**: 只处理文本消息
✅ **错误恢复**: 提纯失败自动重试
✅ **日志完整**: 所有操作有日志记录

---

## 📊 实现阶段

### Phase 1: 基础框架 ⭐⭐⭐⭐⭐
env_config.py → skill_loader.py → 目录结构

### Phase 2: 记忆管理 ⭐⭐⭐⭐
memory_manager.py (存储) → memory_manager.py (提纯)

### Phase 3: 聊天集成 ⭐⭐⭐⭐
agent_pool.py → chat_manager.py → websocket_server.py集成

### Phase 4: 定时任务 ⭐⭐⭐
定时提纯调度器

### Phase 5: 测试优化 ⭐⭐
端到端测试、性能调优

---

## ❓ 需要确认的细节

1. **Skill目录位置**: 是 `skills/exes/songong/` 吗？其中 SKILL.md 包含 persona 和 memory 的完整内容吗？

2. **LLM调用超时**: 如果LLM调用失败，是否返回一个通用回复（如"嗯"）？

3. **提纯LLM参数**: 提纯时的temperature和max_tokens是否与普通聊天相同？

4. **Agent内存限制**: 一个Agent对象在内存中保留多久？是否需要定期清理长期未使用的Agent？

5. **并发用户**: 系统预计支持多少个并发用户？是否需要连接池管理？

---

**下一步**: 待你确认上述细节无误后，我将进入**实现阶段**，按Phase顺序逐步构建系统。
