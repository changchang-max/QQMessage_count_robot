# 📚 文档索引

本项目包含LangChain聊天系统的完整实现。以下是文档导航。

## 🚀 快速开始

**新手推荐阅读顺序**:

1. **[QUICK_START.md](QUICK_START.md)** ⭐ - **从这里开始！**
   - 快速启动步骤
   - 配置说明
   - 基本测试

2. **[COMPLETION_REPORT.md](COMPLETION_REPORT.md)** - 项目完成总结
   - 实现摘要
   - 系统架构
   - 统计数据

3. **[README.md](README.md)** - 项目主文档
   - 功能特性
   - 使用说明
   - 配置方法

---

## 📖 详细文档

### 设计文档

#### **[SPEC_LANGCHAIN_CHAT.md](SPEC_LANGCHAIN_CHAT.md)** (687行)
完整的系统设计文档，包含：
- 系统架构设计
- 模块功能设计
- 数据流程
- 实现细节

**适合**: 想深入了解系统设计的开发者

#### **[SPEC_SUMMARY.md](SPEC_SUMMARY.md)** (171行)
Spec要点总结：
- 系统概览
- 核心模块表格
- 关键技术点

**适合**: 快速了解系统设计

### 实现文档

#### **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** (314行)
实现完成总结，包含：
- 完成的工作清单
- 文件变更说明
- 工作流程说明
- 测试建议
- 故障排查

**适合**: 了解实现细节

#### **[CHECKLIST.md](CHECKLIST.md)** (281行)
实现检查清单：
- 模块实现验证
- 功能验证
- 代码统计
- 下一步操作

**适合**: 验证实现完整性

---

## 🔧 技术参考

### 模块说明

#### 新建模块

| 文件 | 行数 | 功能 |
|------|------|------|
| `function/env_config.py` | 140 | 环境配置管理 |
| `function/skill_loader.py` | 196 | Skill文件加载 |
| `function/memory_manager.py` | 371 | 对话记忆管理 |
| `function/agent_pool.py` | 269 | LangChain Agent对象池 |
| `function/chat_manager.py` | 311 | 聊天业务管理 |

#### 修改文件

| 文件 | 变更 | 说明 |
|------|------|------|
| `function/websocket_server.py` | 集成ChatManager | 添加私聊处理 |
| `config.py` | 新增LLM配置 | 添加LLM和定时任务配置 |
| `requirements.txt` | 新增依赖 | langchain, aiohttp等 |

---

## 📊 数据结构

### 用户数据目录

```
data/messages/
└── {user_qq}/              用户ID目录
    ├── 2026-06-29.md       当天对话记录
    ├── 2026_6_28_refine.md 提纯后的记忆
    └── metadata.json       用户元数据
```

### 对话记录格式

```markdown
[14:30:25] 用户: 消息内容
[14:30:28] 机器人: 回复内容

[14:31:10] 用户: 另一条消息
[14:31:12] 机器人: 另一条回复
```

---

## ⚙️ 配置指南

### environment.env 新增配置

```env
# LLM API配置
AGNES_API_KEY=your_api_key
AGNES_BASE_URL=https://apihub.agnes-ai.com/v1
AGNES_MODEL=agnes-2.0-flash

# Agent配置
AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=500

# 定时提纯配置
REFINE_HOUR=4
REFINE_MINUTE=0

# 其他配置
DEFAULT_SKILL_NAME=songong
```

### config.py 新增配置

- `PROJECT_ROOT` - 项目根目录
- `SKILLS_DIR` - Skill文件目录
- `USER_MESSAGES_DIR` - 用户数据目录
- `AGNES_*` - LLM配置
- `AGENT_*` - Agent参数
- `REFINE_*` - 定时任务配置

---

## 🔄 工作流程

### 用户私聊流程

```
1. 用户发送私聊消息
   ↓
2. NapCat接收消息
   ↓
3. WebSocket服务器接收
   ↓
4. ChatManager处理
   ├─ Agent获取/创建
   ├─ LLM生成回复
   ├─ 保存对话记录
   └─ 重置心跳
   ↓
5. 发送回复给用户
```

### 定时提纯流程

```
每日 04:00
   ↓
定时任务触发
   ↓
遍历所有用户
   ├─ 查找未提纯记忆
   ├─ 调用LLM提纯
   ├─ 生成*_refine.md
   └─ 删除原始记忆
   ↓
提纯完成
```

---

## 🧪 测试指南

### 基本功能测试

```python
# 1. 测试配置加载
from function.env_config import EnvConfig
config = EnvConfig.load()
print(f"API Key: {config.AGNES_API_KEY[:20]}...")

# 2. 测试Skill加载
from function.skill_loader import SkillLoader
loader = SkillLoader(config.SKILLS_DIR)
skill = loader.load_skill("songong")
print(f"Skill: {skill['name']}")

# 3. 测试记忆保存
from function.memory_manager import MemoryManager
mem = MemoryManager(config.USER_MESSAGES_DIR)
mem.save_conversation(123456, "14:30:25", "你好", "你好啊")
print(mem.load_today_context(123456))
```

### 集成测试

1. 启动应用: `python main.py`
2. 发送测试消息
3. 验证回复
4. 检查文件生成

---

## 📞 常见问题

### Q: 消息不回复?
A: 检查environment.env中的API Key是否正确

### Q: 定时提纯不执行?
A: 检查REFINE_HOUR和REFINE_MINUTE配置，等待指定时间

### Q: 文件保存失败?
A: 检查data/messages目录权限

**更多问题**: 见各文档的故障排查部分

---

## 📈 统计

- **核心代码**: 1,526行
- **文档**: 1,773行
- **新建模块**: 6个
- **修改文件**: 3个
- **文档文件**: 6个

---

## 🎯 快速链接

| 需求 | 推荐文档 |
|------|---------|
| 快速启动 | [QUICK_START.md](QUICK_START.md) |
| 了解设计 | [SPEC_LANGCHAIN_CHAT.md](SPEC_LANGCHAIN_CHAT.md) |
| 了解实现 | [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) |
| 验证完成 | [CHECKLIST.md](CHECKLIST.md) |
| 查看总结 | [COMPLETION_REPORT.md](COMPLETION_REPORT.md) |
| 项目信息 | [README.md](README.md) |

---

**项目状态**: ✅ Phase 1-3 完成  
**最后更新**: 2026-06-29  
**版本**: v1.0

---

*选择上面的文档开始阅读，或运行 `python main.py` 启动应用！*
