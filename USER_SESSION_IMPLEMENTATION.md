# 用户会话线程管理系统 - 实现文档

## 概述

本次更新实现了**为每个用户创建独立线程和Agent对象**的机制，包含**3分钟无活动自动清理**功能。

## 核心特性

### 1. 每用户独立线程
- 每个用户的聊天会话运行在独立的线程中
- 每个线程有自己的事件循环（asyncio event loop）
- 完全隔离，互不干扰

### 2. 独立Agent对象
- 每个用户拥有独立的LangChain Agent实例
- 加载用户专属的skill配置和记忆上下文
- 独立的system_prompt和对话历史

### 3. 自动超时清理
- 用户停止发送消息后，计时器开始倒计时
- 默认180秒（3分钟）无活动自动清理
- 释放线程、Agent对象和相关资源

### 4. 活动重置机制
- 用户发送新消息时，自动重置超时计时器
- 会话保持活跃状态
- 记忆上下文自动更新

## 架构设计

### 核心模块

#### 1. `user_session_manager.py`
**UserSession类** - 单个用户的会话
- 管理独立线程的生命周期
- 创建和管理Agent对象
- 实现超时定时器和自动清理

**UserSessionManager类** - 会话管理器
- 统一管理所有用户会话
- 提供跨线程消息传递接口
- 会话创建和销毁

#### 2. `agent_pool.py`（更新）
- 增加`use_session_mode`参数（默认True）
- 支持会话模式和传统模式两种运行方式
- 向后兼容

#### 3. `chat_manager.py`（更新）
- 接受`use_session_mode`参数
- 新增`shutdown()`方法用于资源清理
- 增强`get_stats()`显示会话详情

#### 4. `websocket_server.py`（更新）
- 初始化时传递`use_session_mode`
- 启动时显示运行模式
- 实现`_cleanup()`方法确保优雅关闭

#### 5. `env_config.py`（更新）
- 新增`SESSION_TIMEOUT_SECONDS`配置项
- 默认值180秒（3分钟）

### 数据流

```
用户消息 
  → WebSocketServer 
  → ChatManager 
  → AgentPool 
  → UserSessionManager 
  → UserSession (独立线程)
  → Agent.generate_response() 
  → 返回回复
```

### 线程模型

```
主线程 (WebSocket Server)
  │
  ├─ 用户A会话线程
  │   ├─ asyncio event loop
  │   ├─ Agent对象
  │   └─ 超时定时器
  │
  ├─ 用户B会话线程
  │   ├─ asyncio event loop
  │   ├─ Agent对象
  │   └─ 超时定时器
  │
  └─ 用户C会话线程
      ├─ asyncio event loop
      ├─ Agent对象
      └─ 超时定时器
```

## 配置说明

### environment.env配置

```bash
# 用户会话超时时间（秒）
# 用户停止发送消息后多久自动关闭会话线程
# 每个用户有独立的线程和Agent对象，超时后自动释放资源
# 默认值: 180秒（3分钟）
SESSION_TIMEOUT_SECONDS=180
```

**建议值：**
- 快速响应场景：60-120秒
- 正常场景：180-300秒（3-5分钟）
- 长时间对话：600-900秒（10-15分钟）

## 使用方式

### 1. 默认启用（推荐）

系统默认使用会话模式，无需额外配置：

```python
# 自动使用会话模式
server = WebSocketServer()
server.run()
```

### 2. 显式控制

可以手动指定运行模式：

```python
# 启用会话模式（默认）
server = WebSocketServer(use_session_mode=True)

# 或使用传统模式（不推荐）
server = WebSocketServer(use_session_mode=False)
```

### 3. 查看会话状态

```python
# 在ChatManager中
stats = chat_manager.get_stats()
print(f"活跃会话数: {stats['active_agents']}")
print(f"会话模式: {stats['use_session_mode']}")
print(f"会话详情: {stats['sessions']}")

# 输出示例：
# {
#   "active_agents": 3,
#   "use_session_mode": True,
#   "sessions": {
#     "1234567890": {
#       "user_qq": 1234567890,
#       "skill_name": "songong",
#       "is_active": True,
#       "last_activity": "2026-07-02 14:30:15",
#       "thread_id": 12345,
#       "timeout_seconds": 180
#     }
#   }
# }
```

## 测试验证

### 测试脚本

#### 1. `test_session_mock.py`
Mock测试，不需要真实LLM API：
```bash
python test_session_mock.py
```

验证内容：
- ✓ 单用户会话创建和响应
- ✓ 多用户会话隔离（独立线程验证）
- ✓ 会话超时机制

#### 2. `test_user_session.py`
完整测试，需要配置LLM API：
```bash
python test_user_session.py
```

验证内容：
- 真实Agent创建和LLM调用
- 跨线程消息传递
- 记忆上下文更新
- 超时和重新激活

### 测试结果示例

```
============================================================
测试2: 多用户会话隔离
============================================================
[测试] 同时为 3 个用户创建会话
  ✓ 用户 2222222222: Mock回复给用户2222222222...
  ✓ 用户 3333333333: Mock回复给用户3333333333...
  ✓ 用户 4444444444: Mock回复给用户4444444444...

[会话状态] 活跃会话数: 4

[线程隔离]
  - 用户 1111111111: 线程ID = 9888
  - 用户 2222222222: 线程ID = 36748
  - 用户 3333333333: 线程ID = 15408
  - 用户 4444444444: 线程ID = 16304
  ✓ 每个用户使用独立线程

✓ 测试2通过
```

## 工作流程

### 1. 新用户首次发送消息

```
1. WebSocket收到消息
2. SessionManager检查用户会话是否存在
3. 不存在 → 创建新的UserSession
4. 启动独立线程
5. 线程中创建事件循环
6. 初始化Agent对象（加载skill + 用户记忆）
7. 处理消息并返回回复
8. 启动超时定时器（180秒）
```

### 2. 用户继续对话

```
1. 收到新消息
2. SessionManager找到已存在的会话
3. 重置超时定时器
4. 跨线程提交消息到用户的事件循环
5. Agent生成回复
6. 返回结果
7. 更新记忆上下文
```

### 3. 用户停止发送消息

```
1. 超时定时器倒计时
2. 3分钟后触发超时事件
3. 检查是否真的超时（防止定时器延迟）
4. 停止事件循环
5. 清理Agent对象
6. 关闭线程
7. 从SessionManager移除会话
8. 释放所有资源
```

### 4. 用户重新发送消息（超时后）

```
1. SessionManager检查会话 → 不存在或已失效
2. 创建新的会话（同流程1）
3. 重新加载用户记忆和skill
4. 继续对话
```

## 资源管理

### 内存占用

每个活跃会话占用：
- 线程开销：~1-2MB
- Agent对象：~5-10MB（取决于模型）
- 事件循环：~1MB
- 总计：约10-15MB/用户

**建议：**
- 10个并发用户：约100-150MB
- 100个并发用户：约1-1.5GB
- 根据服务器配置调整`SESSION_TIMEOUT_SECONDS`

### 资源清理

#### 自动清理
- 用户超时 → 自动清理
- 程序退出 → 调用`shutdown()`清理所有会话

#### 手动清理
```python
# 清理特定用户
agent_pool.clear_agent(user_qq=1234567890)

# 清理所有会话
agent_pool.clear_agent_cache()
```

## 优势与对比

### 新架构（会话模式）

**优势：**
- ✅ 完全隔离，互不影响
- ✅ 并发性能好
- ✅ 自动资源管理
- ✅ 可单独重启某个用户会话

**适用场景：**
- 多用户并发聊天
- 长时间运行的服务
- 需要高可靠性的场景

### 传统架构

**优势：**
- ✅ 实现简单
- ✅ 内存占用略低
- ✅ 适合单用户或低并发

**适用场景：**
- 测试和开发
- 单用户场景
- 资源受限环境

## 日志示例

### 启动日志
```
[WebSocketServer] ChatManager初始化成功 [OK] [会话模式（独立线程）]
服务器已启动，监听 0.0.0.0:9001
运行模式: 会话模式（独立线程，3分钟超时）
```

### 会话创建日志
```
创建用户会话 [1234567890] skill=songong, timeout=180s
会话线程已启动 [1234567890] thread_id=12345
会话Agent初始化完成 [1234567890]
```

### 超时清理日志
```
会话超时 [1234567890] 无活动时间: 180.5s
会话资源已清理 [1234567890]
会话已从管理器移除 [1234567890]
```

## 故障排查

### 问题1：会话创建失败

**症状：** `Exception: 事件循环初始化超时`

**原因：**
- LangChain导入失败
- API配置错误
- Skill文件缺失

**解决：**
```bash
# 检查LangChain安装
pip install langchain langchain-openai

# 验证环境配置
python -c "from function.env_config import EnvConfig; cfg=EnvConfig.load(); print(cfg.AGNES_API_KEY)"
```

### 问题2：会话未超时

**症状：** 会话在超时时间后仍然活跃

**原因：**
- 超时计时器未正确重置
- 有其他消息持续重置计时器

**检查：**
```python
# 查看会话最后活动时间
stats = chat_manager.get_stats()
for qq, session in stats['sessions'].items():
    print(f"用户 {qq}: {session['last_activity']}")
```

### 问题3：内存占用过高

**症状：** 进程内存持续增长

**原因：**
- 超时时间过长导致会话堆积
- 会话未正确清理

**解决：**
```bash
# 减小超时时间
# 在environment.env中
SESSION_TIMEOUT_SECONDS=60

# 或手动清理
python -c "from function.chat_manager import ChatManager; cm=ChatManager(); cm.agent_pool.clear_agent_cache()"
```

## 最佳实践

### 1. 生产环境配置

```bash
# environment.env
SESSION_TIMEOUT_SECONDS=300  # 5分钟
RESPONSE_MODE=normal
ENABLE_DYNAMIC_MODE=true
```

### 2. 开发环境配置

```bash
# environment.env
SESSION_TIMEOUT_SECONDS=60  # 1分钟（便于测试）
RESPONSE_MODE=relaxed
```

### 3. 监控建议

定期检查会话状态：
```python
import schedule

def check_sessions():
    stats = chat_manager.get_stats()
    logger.info(f"活跃会话数: {stats['active_agents']}")
    if stats['active_agents'] > 100:
        logger.warning("会话数量过多，考虑减小SESSION_TIMEOUT_SECONDS")

schedule.every(5).minutes.do(check_sessions)
```

### 4. 优雅关闭

```python
import signal
import sys

def signal_handler(sig, frame):
    print("正在关闭服务器...")
    chat_manager.shutdown()  # 关闭所有会话
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
```

## 未来改进方向

### 1. 会话持久化
- 将活跃会话状态保存到Redis
- 服务重启后恢复会话

### 2. 负载均衡
- 多实例部署
- 根据用户QQ哈希分配到不同实例

### 3. 动态超时调整
- 根据用户活跃度动态调整超时时间
- VIP用户更长的超时时间

### 4. 资源限制
- 设置最大并发会话数
- 超过限制时排队或拒绝新会话

## 总结

本次更新实现了完整的**每用户独立线程**机制，包含：

✅ **核心功能**
- 每用户独立线程和Agent对象
- 3分钟无活动自动清理
- 跨线程消息传递
- 优雅的资源管理

✅ **生产就绪**
- 完整的错误处理
- 详细的日志记录
- 配置化的超时时间
- 向后兼容

✅ **已测试验证**
- 单用户会话创建
- 多用户隔离
- 超时清理机制
- 活动重置

该架构为高并发、多用户场景提供了稳定可靠的基础。
